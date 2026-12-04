"""Tutorial retrieval and recommendation for E-CYCLE devices."""

from recovery_engine.knowledge_loader import load_knowledge_base


_OUTCOME_TERMS = {
    "repair": ("repair", "fix", "replace", "troubleshoot", "maintenance"),
    "repurpose": ("repurpose", "convert", "turn into", "reuse as"),
    "component reuse": (
        "component reuse",
        "component_reuse",
        "reuse component",
        "recover and reuse",
        "salvage",
    ),
    "recycling": ("recycl", "disposal", "e-waste"),
}


def _normalize(value):
    return " ".join(str(value).casefold().replace("_", " ").split())


def get_tutorials(device_type):
    """Return tutorials for a supported device type."""
    device = _normalize(device_type)
    if device not in ("mobile", "laptop"):
        raise ValueError("device_type must be 'mobile' or 'laptop'.")

    tutorial_data = load_knowledge_base()[f"{device}_tutorials"]
    if isinstance(tutorial_data, dict):
        return tutorial_data.get("tutorials", [])
    return tutorial_data


def _tutorial_text(tutorial):
    searchable_fields = (
        tutorial.get("title", ""),
        tutorial.get("category", ""),
        tutorial.get("pathway_type", ""),
        tutorial.get("description", ""),
    )
    return _normalize(" ".join(str(value) for value in searchable_fields))


def _matches_outcome(tutorial, intended_outcome):
    requested = _normalize(intended_outcome)
    searchable_text = _tutorial_text(tutorial)
    if requested in _OUTCOME_TERMS:
        return any(term in searchable_text for term in _OUTCOME_TERMS[requested])
    return requested in searchable_text


def _skill_rank(tutorial, skill_level):
    requested = _normalize(skill_level)
    tutorial_level = _normalize(
        tutorial.get("difficulty", tutorial.get("skill_level", ""))
    )
    if requested == "beginner" and tutorial_level == "beginner":
        return 1
    if requested and tutorial_level == requested:
        return 1
    return 0


def recommend_tutorials(device_type, skill_level=None, intended_outcome=None):
    """Return ranked tutorials, preserving each source tutorial unchanged."""
    tutorials = get_tutorials(device_type)
    recommendations = tutorials

    if intended_outcome:
        recommendations = [
            tutorial
            for tutorial in tutorials
            if _matches_outcome(tutorial, intended_outcome)
        ]

    if skill_level:
        recommendations = sorted(
            recommendations,
            key=lambda tutorial: _skill_rank(tutorial, skill_level),
            reverse=True,
        )

    result = {
        "device_type": _normalize(device_type),
        "tutorials": recommendations,
    }
    if not recommendations:
        outcome_text = (
            f" for the intended outcome '{intended_outcome}'"
            if intended_outcome
            else ""
        )
        result["message"] = (
            f"No {_normalize(device_type)} tutorials matched{outcome_text}. "
            "Try another outcome or device type."
        )
    return result
