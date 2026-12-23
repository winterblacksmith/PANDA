import json

import httpx
import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from plan_drafting import draft_plan, export_draft, local_layout
from property_profile import DEMO_INPUT, build_profile


def _demo_profile(**overrides):
    profile, errors = build_profile({**DEMO_INPUT, **overrides})
    assert not errors
    return profile


def test_draft_uses_all_supplied_facts_and_separates_acreage_scopes():
    profile = _demo_profile()
    draft = draft_plan(profile)
    assert "Demo Woodland" in draft.introduction
    assert "Maintain wildlife habitat [G01]" in draft.introduction
    assert "total property area is 80 acres. [A01]" in draft.location
    assert "area covered by this draft is reported as about 60 acres. [A02]" in draft.location
    assert "forest area is 52.5 acres. [A03]" in draft.location
    assert "Reported access description:" in draft.location
    assert all(f"[{fact.id}]" in draft.introduction + draft.location for fact in profile.facts)


def test_unknown_is_not_zero_and_explicit_zero_forest_is_preserved():
    profile = _demo_profile(plan_acres="unknown", forest_acres="0", access="", goals="")
    draft = draft_plan(profile)
    assert "Area this plan covers" in profile.missing
    assert "Owner goals" in profile.missing
    assert "Reported access description" in profile.missing
    assert "[A02]" not in draft.location
    assert "[L05]" not in draft.location
    assert "forest area is 0 acres. [A03]" in draft.location
    assert "Reported owner goals" not in draft.introduction


@pytest.mark.parametrize(("changes", "message"), [
    ({"state": "unknown", "town": ""}, "Add the state"),
    ({"project": "  "}, "Add a property label"),
    ({"total_acres": "1,2"}, "enter acres as a number"),
    ({"plan_acres": "90"}, "exceeds total property area"),
    ({"total_acres": "0"}, "enter a positive acreage"),
    ({"as_of": "2025-02-30"}, "enter a valid date"),
    ({"goals": "X" * 181}, "up to 8 goals"),
])
def test_invalid_input_blocks_fact_confirmation(changes, message):
    _, errors = build_profile({**DEMO_INPUT, **changes})
    assert any(message in error for error in errors)


def test_model_can_change_layout_but_does_not_receive_property_values():
    profile = _demo_profile()

    def mock_model(summary):
        assert summary == {
            "goal_count": 2, "acreage_scope_count": 3,
            "has_access_description": True, "has_landscape_context": True,
        }
        return '{"voice":"formal","location_order":"access_first"}'

    draft = draft_plan(profile, choose_layout=mock_model)
    assert "Local qwen2.5:3b" in draft.method
    assert draft.introduction.startswith("This draft concerns")
    assert draft.location.index("[L05]") < draft.location.index("[A01]")
    assert all(f"[{fact.id}]" in draft.introduction + draft.location for fact in profile.facts)


@pytest.mark.parametrize("invalid_reply", [
    'There are 5,000 acres.',
    '{"voice":"formal","location_order":"access_first","note":"No easements"}',
    '{"voice":"5,000 acres","location_order":"area_first"}',
    '{"voice":"plain"}',
    'null',
])
def test_invalid_model_output_uses_templates_without_copying_model_text(invalid_reply):
    profile = _demo_profile()
    draft = draft_plan(profile, choose_layout=lambda _: invalid_reply)
    assert draft.model_unavailable
    assert draft.introduction == draft_plan(profile).introduction
    assert draft.location == draft_plan(profile).location


def test_local_ollama_request_uses_literal_loopback_and_ignores_environment(monkeypatch):
    monkeypatch.setenv("PANDA_INFERENCE_URL", "https://example.invalid")
    monkeypatch.setenv("OLLAMA_HOST", "https://example.invalid")
    message = '{"voice":"formal","location_order":"area_first"}'
    original_client = httpx.Client
    requests = []

    def serve(request):
        requests.append(request)
        return httpx.Response(200, json={"done": True, "message": {"content": message}})

    def client(**kwargs):
        assert kwargs["trust_env"] is False and kwargs["follow_redirects"] is False
        return original_client(transport=httpx.MockTransport(serve), **kwargs)

    monkeypatch.setattr(httpx, "Client", client)
    draft = draft_plan(_demo_profile(), choose_layout=local_layout)
    assert not draft.model_unavailable
    assert len(requests) == 1
    assert str(requests[0].url) == "http://127.0.0.1:11434/api/chat"
    assert "Authorization" not in requests[0].headers
    payload = json.loads(requests[0].content)
    assert payload["model"] == "qwen2.5:3b" and payload["stream"] is False
    assert "Demo Woodland" not in json.dumps(payload)
    assert "DEMO-001" not in json.dumps(payload)


def test_unreachable_model_falls_back_and_export_marks_edits_unverified():
    profile = _demo_profile()

    def offline(_):
        raise httpx.ConnectError("offline")

    draft = draft_plan(profile, choose_layout=offline)
    assert draft.model_unavailable
    text = export_draft(profile, draft, "Edited introduction", draft.location)
    assert text.startswith("DRAFT - NOT APPROVED")
    assert "edits are present and have not been fact-checked" in text
    assert "Edited introduction" in text
    assert "[A02] Area this plan covers: about 60 acres (source: Questionnaire)" in text


@pytest.fixture
def local_app(monkeypatch):
    for key in ("RAILWAY_ENVIRONMENT", "RAILWAY_ENVIRONMENT_NAME", "RAILWAY_PROJECT_ID"):
        monkeypatch.delenv(key, raising=False)
    original = st.get_option
    monkeypatch.setattr(st, "get_option", lambda key: "127.0.0.1" if key == "server.address" else original(key))
    return AppTest.from_file("landowner_prototype.py", default_timeout=10)


def _review(app):
    next(button for button in app.button if button.label == "Review fact sheet").click().run()
    assert not app.exception


def test_complete_streamlit_workflow_and_stale_draft_invalidation(local_app, tmp_path, monkeypatch):
    storage = tmp_path / "prototype-must-not-write-here"
    monkeypatch.setenv("PANDA_STORAGE_DIR", str(storage))
    app = local_app.run()
    assert not app.exception
    assert not any(button.label == "Confirm facts and generate draft" for button in app.button)
    _review(app)
    assert any("property label" in error.value for error in app.error)

    app.button(key="plan_load_example").click().run()
    _review(app)
    assert not app.error and app.table
    app.button(key="plan_generate").click().run()
    assert not app.exception
    assert "Demo Woodland" in app.text_area(key="plan_edit_introduction").value
    assert "about 60 acres" in app.text_area(key="plan_edit_location").value
    assert app.get("download_button")
    app.text_area(key="plan_edit_introduction").set_value("Edited for review").run()
    assert app.text_area(key="plan_edit_introduction").value == "Edited for review"

    app.text_input(key="plan_plan_acres").set_value("55")
    _review(app)
    assert not app.get("download_button")
    app.button(key="plan_generate").click().run()
    assert "55 acres" in app.text_area(key="plan_edit_location").value
    app.button(key="plan_clear").click().run()
    assert app.text_input(key="plan_project").value == ""
    assert not app.get("download_button")
    assert not storage.exists()


def test_hosted_railway_runtime_is_blocked(local_app, monkeypatch):
    monkeypatch.setenv("RAILWAY_PROJECT_ID", "fake")
    app = local_app.run()
    assert not app.exception
    assert any("requires a local Streamlit server" in error.value for error in app.error)
    assert not app.text_input
