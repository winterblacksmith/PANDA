"""Local-only PANDA prototype: questionnaire, fact review and editable draft."""

import os

import streamlit as st

from plan_drafting import draft_plan, export_draft, local_layout
from property_profile import DEMO_INPUT, FIELDS, FIELD_LABELS, FIELD_LIMITS, build_profile


PREFIX = "plan_"
EDIT_KEYS = ("plan_edit_introduction", "plan_edit_location")


def _invalidate_draft() -> None:
    for key in ("plan_draft", *EDIT_KEYS):
        st.session_state.pop(key, None)


def _replace_intake(entries: dict[str, str]) -> None:
    for key, _, _, _ in FIELDS:
        st.session_state[PREFIX + key] = entries.get(key, "")
    st.session_state["plan_goals"] = entries.get("goals", "")
    st.session_state.pop("plan_profile", None)
    st.session_state.pop("plan_errors", None)
    st.session_state.pop("plan_use_model", None)
    _invalidate_draft()


def _field(key: str, placeholder: str = "") -> str:
    return st.text_input(FIELD_LABELS[key], key=PREFIX + key,
                         max_chars=FIELD_LIMITS[key], placeholder=placeholder)


def main() -> None:
    st.set_page_config(page_title="PANDA | Landowner plan prototype", layout="wide")
    st.title("Landowner plan drafting")
    if (st.get_option("server.address") != "127.0.0.1"
            or any(os.environ.get(key) for key in (
                "RAILWAY_ENVIRONMENT", "RAILWAY_ENVIRONMENT_NAME", "RAILWAY_PROJECT_ID"
            ))):
        st.error("This prototype requires a local Streamlit server bound to 127.0.0.1. "
                 "Do not deploy it to Railway or share it through a tunnel.")
        st.stop()

    st.warning("Prototype: use synthetic or approved redacted information only. "
               "This is not a confidential workspace or an approved management plan.")
    st.caption("Form and draft stay in this session until you download them. "
               "No uploads, database saves, GIS lookups, or hosted model calls.")
    actions = st.columns(2)
    actions[0].button("Load fictional example", key="plan_load_example",
                      on_click=_replace_intake, args=(DEMO_INPUT,))
    actions[1].button("Clear questionnaire and draft", key="plan_clear",
                      on_click=_replace_intake, args=({},))

    st.header("1. Property questionnaire")
    with st.form("plan_intake"):
        st.caption("Provide a label, a state, and at least a town or county. "
                   "Leave anything else blank if unknown. For approximate acres, enter ~40.")
        project, geography = st.columns(2)
        with project:
            entries = {key: _field(key) for key in ("project", "purpose", "as_of")}
        with geography:
            entries.update((key, _field(key)) for key in ("town", "county", "state"))
        for key, col in zip(("total_acres", "plan_acres", "forest_acres"), st.columns(3)):
            with col:
                entries[key] = _field(key, "e.g. ~40")
        for key in ("parcel", "access", "context"):
            entries[key] = _field(key)
        entries["goals"] = st.text_area("Owner goals (one per line)", key="plan_goals",
                                        max_chars=1450)
        submitted = st.form_submit_button("Review fact sheet", type="primary")

    if submitted:
        _invalidate_draft()
        profile, errors = build_profile(entries)
        st.session_state["plan_profile"] = None if errors else profile
        st.session_state["plan_errors"] = errors
    for error in st.session_state.get("plan_errors", ()):
        st.error(error)
    profile = st.session_state.get("plan_profile")
    if profile is None:
        return

    st.header("2. Confirm the fact sheet")
    st.caption("This is the last submitted questionnaire. If you edit the form, "
               "submit Review fact sheet again to use the changes and clear the old draft.")
    st.table([{"ID": fact.id, "Field": fact.label, "Value": fact.value, "Source": fact.source}
              for fact in profile.facts])
    if profile.missing:
        with st.expander("Missing information to confirm"):
            for label in profile.missing:
                st.text(f"Confirm {label} if needed.")
    use_model = st.checkbox("Let local Qwen choose wording style and location paragraph order",
                            key="plan_use_model",
                            help="Optional. Sends only field counts and availability to "
                                 "Ollama on this computer. No property values are sent.")
    if st.button("Confirm facts and generate draft", type="primary", key="plan_generate"):
        with st.spinner("Preparing the two sections…"):
            draft = draft_plan(profile, choose_layout=local_layout if use_model else None)
        st.session_state["plan_draft"] = draft
        st.session_state[EDIT_KEYS[0]] = draft.introduction
        st.session_state[EDIT_KEYS[1]] = draft.location

    draft = st.session_state.get("plan_draft")
    if draft is None:
        return
    st.header("3. Review and edit the draft")
    st.caption(f"Drafting method: {draft.method}. Not approved; review against the fact sheet above.")
    if draft.model_unavailable:
        st.info("Local Qwen did not return a usable layout. PANDA used its template instead; "
                "no hosted model was called.")
    st.caption("References in brackets point to the supplied fact sheet. "
               "Manual edits are not automatically checked.")
    introduction = st.text_area("Introduction", key=EDIT_KEYS[0], height=220)
    location = st.text_area("Property Location and Description", key=EDIT_KEYS[1], height=280)
    st.download_button("Download draft and fact sheet", key="plan_download",
                       data=export_draft(profile, draft, introduction, location),
                       file_name="panda-landowner-draft.txt", mime="text/plain")


if __name__ == "__main__":
    main()
