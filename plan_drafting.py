"""Evidence-linked plan drafts; optional local model chooses layout, never facts."""

from collections.abc import Callable
from dataclasses import dataclass
import json

import httpx

from property_profile import Fact, PropertyProfile


MODEL = "qwen2.5:3b"
LOCAL_CHAT_URL = "http://127.0.0.1:11434/api/chat"
STYLES = ("plain", "formal")
LAYOUTS = ("area_first", "access_first")
STRUCTURE = {
    "type": "object",
    "properties": {
        "voice": {"type": "string", "enum": list(STYLES)},
        "location_order": {"type": "string", "enum": list(LAYOUTS)},
    },
    "required": ["voice", "location_order"],
    "additionalProperties": False,
}


@dataclass(frozen=True)
class PlanDraft:
    introduction: str
    location: str
    method: str
    model_unavailable: bool = False


def local_layout(summary: dict[str, int | bool]) -> str:
    """Send field availability, never property values, to only local Ollama."""
    with httpx.Client(
        trust_env=False, follow_redirects=False, timeout=httpx.Timeout(45.0, connect=1.5),
    ) as client:
        response = client.post(LOCAL_CHAT_URL, json={
            "model": MODEL,
            "messages": [
                {"role": "system", "content": (
                    "Choose a voice and location paragraph order for a synthetic forestry plan. "
                    "Use formal voice for detailed outlines, otherwise plain. Put area first "
                    "when there are multiple acreage categories, otherwise put known access "
                    "first. Output only the two allowed JSON choices, not prose."
                )},
                {"role": "user", "content": json.dumps(summary)},
            ],
            "format": STRUCTURE,
            "stream": False,
            "options": {"temperature": 0, "num_predict": 64},
        })
        response.raise_for_status()
        result = response.json()
    if not isinstance(result, dict) or result.get("done") is not True:
        raise ValueError("Incomplete local model response")
    message = result.get("message")
    if not isinstance(message, dict) or not isinstance(message.get("content"), str):
        raise ValueError("Invalid local model response")
    return message["content"]


def _outline(raw: str) -> tuple[str, str]:
    choices = json.loads(raw)
    if (not isinstance(choices, dict)
            or set(choices) != {"voice", "location_order"}
            or choices["voice"] not in STYLES
            or choices["location_order"] not in LAYOUTS):
        raise ValueError("Unsupported layout choices")
    return choices["voice"], choices["location_order"]


def _reference(fact: Fact) -> str:
    return f"[{fact.id}]"


def _sentence(prefix: str, fact: Fact) -> str:
    value = fact.value
    punctuation = "" if value.endswith((".", "!", "?")) else "."
    return f"{prefix}{value}{punctuation} {_reference(fact)}"


def draft_plan(
    profile: PropertyProfile,
    *,
    choose_layout: Callable[[dict[str, int | bool]], str] | None = None,
) -> PlanDraft:
    project = profile.fact("P01")
    if not project or not profile.fact("L03") or not (profile.fact("L01") or profile.fact("L02")):
        raise ValueError("Property label and reviewed location are required")

    goals = [fact for fact in profile.facts if fact.id.startswith("G")]
    areas = [fact for fact in profile.facts if fact.id.startswith("A")]
    voice, order = "plain", "area_first"
    method, unavailable = "Template (no model used)", False
    if choose_layout is not None:
        try:
            voice, order = _outline(choose_layout({
                "goal_count": len(goals),
                "acreage_scope_count": len(areas),
                "has_access_description": profile.fact("L05") is not None,
                "has_landscape_context": profile.fact("L06") is not None,
            }))
            method = f"Local {MODEL} layout + fact templates"
        except (httpx.HTTPError, ValueError, TypeError):
            unavailable = True

    if voice == "formal":
        introduction = [f"This draft concerns the woodland property identified as {project.value}. "
                        f"{_reference(project)}"]
    else:
        introduction = [f"This is a draft management-plan introduction for {project.value}. "
                        f"{_reference(project)}"]
    for fact_id in ("P02", "D01"):
        if fact := profile.fact(fact_id):
            introduction[0] += " " + _sentence(
                "Stated plan purpose: " if fact_id == "P02" else "The information is dated ", fact,
            )
    if goals:
        introduction.append("Reported owner goals:\n" + "\n".join(
            f"- {goal.value} {_reference(goal)}" for goal in goals))

    # Keep every location component linked; no jurisdiction lookup.
    jurisdiction = [fact for fact_id in ("L01", "L02", "L03") if (fact := profile.fact(fact_id))]
    location = ["The property is reported to be in " + ", ".join(fact.value for fact in jurisdiction)
                + ". " + " ".join(_reference(fact) for fact in jurisdiction)]
    if parcel := profile.fact("L04"):
        location[0] += " " + _sentence("The supplied parcel or legal reference is ", parcel)
    area_prefixes = {"A01": "The reported total property area is ",
                     "A02": "The area covered by this draft is reported as ",
                     "A03": "The reported forest area is "}
    areas_text = [_sentence(area_prefixes[fact.id], fact) for fact in areas]
    context_prefixes = {"L05": "Reported access description: ", "L06": "Reported landscape context: "}
    context = [_sentence(context_prefixes[fact_id], fact) for fact_id in ("L05", "L06")
               if (fact := profile.fact(fact_id))]
    blocks = (areas_text, context) if order == "area_first" else (context, areas_text)
    location.extend(" ".join(block) for block in blocks if block)
    return PlanDraft("\n\n".join(introduction), "\n\n".join(location), method, unavailable)


def export_draft(profile: PropertyProfile, draft: PlanDraft, introduction: str, location: str) -> str:
    """Always export as a draft; editor changes are not fact-checked."""
    edits = (introduction, location) != (draft.introduction, draft.location)
    edit_note = "Reviewer edits are present and have not been fact-checked.\n" if edits else ""
    evidence = "\n".join(f"[{fact.id}] {fact.label}: {fact.value} (source: {fact.source})"
                         for fact in profile.facts)
    follow_up = "\n".join(f"- Confirm {label} if needed." for label in profile.missing) or "- None listed."
    return (
        f"DRAFT - NOT APPROVED\n{edit_note}Drafting method: {draft.method}\n"
        "Questionnaire statements are not independently verified.\n\n"
        f"INTRODUCTION\n{introduction}\n\n"
        f"PROPERTY LOCATION AND DESCRIPTION\n{location}\n\n"
        f"QUESTIONNAIRE FACT SHEET\n{evidence}\n\n"
        f"MISSING OR UNKNOWN\n{follow_up}\n"
    )
