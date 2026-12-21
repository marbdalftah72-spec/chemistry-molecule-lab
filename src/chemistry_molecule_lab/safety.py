"""Educational safety screening from simple hazard tags.

This is a teaching aid only. It never replaces official safety data sheets,
institutional procedures, or a qualified risk assessment.
"""

from __future__ import annotations

from .errors import ValidationError
from .validation import require_non_empty_string

# tag -> (severity 1..5, guidance)
HAZARDS: dict[str, tuple[int, str]] = {
    "flammable": (4, "Keep away from ignition sources; use a fume hood."),
    "oxidizer": (4, "Keep away from flammables and reducing agents."),
    "corrosive": (4, "Wear eye protection and gloves; add acid to water."),
    "toxic": (5, "Avoid inhalation and ingestion; work in a fume hood."),
    "irritant": (2, "Avoid skin and eye contact."),
    "explosive": (5, "Handle only under specialist supervision."),
    "water-reactive": (5, "Keep completely dry; never add water."),
    "environmental": (3, "Do not pour down the drain; use chemical waste."),
    "compressed-gas": (3, "Secure cylinders; check regulators before use."),
    "cryogenic": (4, "Insulated gloves and eye protection; watch oxygen levels."),
    "radioactive": (5, "Licensed facilities and monitoring only."),
    "carcinogen": (5, "Minimise exposure; dedicated waste stream."),
}

_INCOMPATIBLE = [
    ({"flammable"}, {"oxidizer"}),
    ({"water-reactive"}, {"corrosive"}),
    ({"explosive"}, {"flammable", "oxidizer"}),
]


def known_hazards() -> list[str]:
    return sorted(HAZARDS)


def _normalise(tags) -> set[str]:
    if isinstance(tags, str):
        tags = [tags]
    result = set()
    for tag in tags:
        key = require_non_empty_string(tag, "hazard tag").lower().replace(" ", "-")
        if key not in HAZARDS:
            raise ValidationError(f"unknown hazard tag {tag!r} (known: {known_hazards()})")
        result.add(key)
    return result


def screen(tags) -> dict:
    """Screen a collection of hazard tags for one substance."""
    normalised = _normalise(tags)
    if not normalised:
        return {"tags": [], "max_severity": 0, "risk_level": "minimal",
                "guidance": ["No hazard tags supplied; still consult the safety data sheet."]}
    severity = max(HAZARDS[tag][0] for tag in normalised)
    level = {1: "low", 2: "low", 3: "moderate", 4: "high", 5: "severe"}[severity]
    return {
        "tags": sorted(normalised),
        "max_severity": severity,
        "risk_level": level,
        "guidance": [HAZARDS[tag][1] for tag in sorted(normalised)],
        "disclaimer": "Educational screening only; consult the official safety data sheet.",
    }


def check_compatibility(tags_a, tags_b) -> dict:
    """Flag simple incompatible hazard-tag combinations between two items."""
    a, b = _normalise(tags_a), _normalise(tags_b)
    conflicts = []
    for left, right in _INCOMPATIBLE:
        if (a & left and b & right) or (b & left and a & right):
            conflicts.append(
                f"{sorted(left)} must be stored away from {sorted(right)}")
    return {"compatible": not conflicts, "conflicts": conflicts}
