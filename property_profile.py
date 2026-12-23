"""Validated, session-only property facts for the synthetic-data prototype."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
import re


@dataclass(frozen=True)
class Fact:
    id: str
    label: str
    value: str
    source: str = "Questionnaire"


@dataclass(frozen=True)
class PropertyProfile:
    facts: tuple[Fact, ...]
    missing: tuple[str, ...]

    def fact(self, fact_id: str) -> Fact | None:
        return next((fact for fact in self.facts if fact.id == fact_id), None)


FIELDS = (
    ("project", "P01", "Property label", 100),
    ("purpose", "P02", "Plan purpose", 240),
    ("town", "L01", "Town / municipality", 100),
    ("county", "L02", "County", 100),
    ("state", "L03", "State", 100),
    ("parcel", "L04", "Parcel or legal reference (as supplied)", 240),
    ("access", "L05", "Reported access description", 240),
    ("context", "L06", "Reported landscape context", 240),
    ("as_of", "D01", "Information date (YYYY-MM-DD)", 10),
    ("total_acres", "A01", "Total property area", 24),
    ("plan_acres", "A02", "Area this plan covers", 24),
    ("forest_acres", "A03", "Forest area on the property", 24),
)
FIELD_LABELS = {key: label for key, _, label, _ in FIELDS}
FIELD_LIMITS = {key: limit for key, _, _, limit in FIELDS}
UNKNOWN = {"", "unknown", "n/a", "not provided"}
ACRES = re.compile(r"(?P<approx>~\s*|(?:about|approx\.?)\s+)?"
                   r"(?P<number>(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]{1,4})?)",
                   re.IGNORECASE)

DEMO_INPUT = {
    "project": "Demo Woodland",
    "purpose": "Document the property's location and the owner's woodland goals",
    "town": "Example Township",
    "county": "Example County",
    "state": "Georgia",
    "parcel": "DEMO-001 (fictional reference)",
    "access": "Existing farm lane from the east",
    "context": "Woodland next to an old field",
    "as_of": "2025-01-15",
    "total_acres": "80",
    "plan_acres": "~60",
    "forest_acres": "52.5",
    "goals": "Maintain wildlife habitat\nKeep the existing walking trail usable",
}


def _clean(value: str) -> str:
    cleaned = " ".join(value.split())
    return "" if cleaned.casefold() in UNKNOWN else cleaned


def build_profile(entries: dict[str, str]) -> tuple[PropertyProfile, tuple[str, ...]]:
    """Separate invalid entries from omissions; neither becomes a made-up fact."""
    facts: list[Fact] = []
    missing: list[str] = []
    errors: list[str] = []
    areas: dict[str, tuple[Decimal, bool]] = {}
    values: dict[str, str] = {}
    for key, fact_id, label, limit in FIELDS:
        value = _clean(entries.get(key, ""))
        values[key] = value
        if not value:
            missing.append(label)
            continue
        if len(value) > limit or not value.isprintable():
            errors.append(f"{label}: enter printable text, up to {limit} characters.")
            continue
        if key.endswith("_acres"):
            match = ACRES.fullmatch(value)
            if not match:
                errors.append(f"{label}: enter acres as a number (e.g. 40.5 or ~40), or leave it blank.")
                continue
            amount = Decimal(match["number"].replace(",", ""))
            if amount < 0 or (amount == 0 and key != "forest_acres"):
                errors.append(f"{label}: enter a positive acreage, or leave it blank if unknown.")
                continue
            approximate = bool(match["approx"])
            areas[key] = amount, approximate
            value = f"{'about ' if approximate else ''}{amount:,f} acres"
        elif key == "as_of":
            try:
                if date.fromisoformat(value).isoformat() != value:
                    raise ValueError
            except ValueError:
                errors.append(f"{label}: enter a valid date such as 2025-01-15.")
                continue
        facts.append(Fact(fact_id, label, value))

    for subset_key in ("plan_acres", "forest_acres"):
        if subset_key in areas and "total_acres" in areas:
            subset, subset_approx = areas[subset_key]
            total, total_approx = areas["total_acres"]
            if subset > total and not (subset_approx or total_approx):
                errors.append(f"{FIELD_LABELS[subset_key]} exceeds total property area. Check the scopes.")

    goals = [goal for line in entries.get("goals", "").splitlines() if (goal := _clean(line))]
    if not goals:
        missing.append("Owner goals")
    elif len(goals) > 8 or any(len(goal) > 180 or not goal.isprintable() for goal in goals):
        errors.append("Owner goals: enter up to 8 goals, one per line (180 characters each).")
    else:
        facts.extend(Fact(f"G{index:02d}", "Owner goal", goal)
                     for index, goal in enumerate(goals, start=1))

    if not values["project"]:
        errors.append("Add a property label before reviewing the fact sheet.")
    if not values["state"] or not (values["town"] or values["county"]):
        errors.append("Add the state and at least a town or county before drafting.")
    return PropertyProfile(tuple(facts), tuple(missing)), tuple(errors)
