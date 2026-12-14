"""Tutorial retrieval and recommendation for E-CYCLE devices."""

from recovery_engine.knowledge_loader import (
    load_knowledge_base,
    load_repair_tutorials,
)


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

_REPAIR_PROBLEMS = {
    "mobile": {
        "software_performance": "Slow or unresponsive software",
        "persistent_software_problem": "Software problem persists after basic checks",
        "charging_issue": "Charging problem",
        "cracked_screen": "Cracked or damaged screen",
        "water_damage": "Water or liquid damage",
        "camera_speaker_issue": "Camera or speaker failure",
        "overheating": "Overheating",
        "battery_swelling": "Swollen battery",
        "exposed_wiring": "Exposed wiring or electrical damage",
        "other": "Other or uncertain problem",
    },
    "laptop": {
        "boot_failure": "Boot failure",
        "software_performance": "Slow or unresponsive software",
        "software_troubleshooting": "Single app or software error",
        "display_damage": "Display damage",
        "keyboard_failure": "Keyboard failure",
        "fan_overheating": "Fan problem or overheating",
        "water_damage": "Water or liquid damage",
        "charging_issue": "Charging problem",
        "ssd_ram_issue": "SSD or RAM problem",
        "battery_swelling": "Swollen battery",
        "exposed_wiring": "Exposed wiring or electrical damage",
        "other": "Other or uncertain problem",
    },
}

_PROFESSIONAL_ONLY_PROBLEMS = {
    "cracked_screen",
    "water_damage",
    "camera_speaker_issue",
    "overheating",
    "battery_swelling",
    "exposed_wiring",
    "boot_failure",
    "display_damage",
    "keyboard_failure",
    "fan_overheating",
    "ssd_ram_issue",
}

_HAZARDOUS_SYMPTOM_TERMS = (
    "swollen",
    "leak",
    "smoke",
    "overheat",
    "unusually hot",
    "hot to touch",
    "burning smell",
    "burnt",
    "water damage",
    "liquid damage",
    "water",
    "liquid",
    "wet",
    "exposed wire",
    "exposed wiring",
    "exposed conductor",
    "spark",
    "fire",
    "electric shock",
    "short circuit",
    "power supply",
    "power adapter",
    "electrical",
    "electrical damage",
    "electrical hazard",
    "frayed",
    "corrosion",
    "bent pin",
    "hissing",
    "crackling",
    "battery",
)

_DEVICE_PATHWAY_GUIDANCE = {
    "mobile": {
        "component reuse": {
            "id": "MOB_COMPONENT_ASSESSMENT_01",
            "pathway_type": "component_reuse",
            "title": "Identify phone components for professional recovery",
            "issue": "Phone component compatibility and safe recovery",
            "description": (
                "Use the existing phone component guide to identify possible "
                "recovery candidates without dismantling the phone."
            ),
            "difficulty": "Beginner",
            "estimated_time": "10-20 minutes",
            "tools": ["Phone model information, if available"],
            "materials": [],
            "steps": [
                "Find the phone model from its exterior label, packaging or settings if it is safe to power on.",
                "Review the listed component functions and note only candidates relevant to the reported condition.",
                "Do not open the phone or attempt to remove a display, camera, speaker, charging port, board or battery.",
                "Ask a qualified recovery provider to inspect condition, model compatibility, data risks and safe removal.",
                "Use the provider's authorised e-waste route for components that are unsuitable for reuse."
            ],
            "expected_outcome": (
                "Potential component candidates are identified for qualified "
                "compatibility and safety assessment, not confirmed as reusable."
            ),
            "safety_requirements": [
                "Phone components require model-specific inspection and testing.",
                "Do not handle internal parts or a damaged battery."
            ],
            "stop_conditions": [
                "Stop if the phone is swollen, hot, wet, leaking, smoking or visibly damaged.",
                "Stop if model identity or safe inspection is uncertain."
            ],
            "compatibility": (
                "Compatibility depends on the exact phone model, part revision, "
                "connector and professional functional testing."
            )
        },
        "recycling": {
            "id": "MOB_RECYCLING_PREP_01",
            "pathway_type": "recycling",
            "title": "Prepare a phone for responsible recycling",
            "issue": "Preparing an unwanted phone for authorised handover",
            "description": (
                "Prepare only an intact, cool, dry phone for handover; do not "
                "dismantle it for material extraction."
            ),
            "difficulty": "Beginner",
            "estimated_time": "15-30 minutes",
            "tools": ["A separate backup destination, if needed"],
            "materials": ["Phone and detachable accessories"],
            "steps": [
                "Check that the phone is cool, dry and has no swelling, leakage, smoke or exposed damage. If not, stop and follow professional handover guidance.",
                "Back up important information, sign out of accounts and follow the maker's data-preparation guidance.",
                "Remove only a SIM card or removable memory card designed to detach without opening the phone or disturbing a battery.",
                "Keep the phone, battery and electronic accessories out of household rubbish and ordinary mixed recycling.",
                "Confirm that a locally authorised e-waste facility accepts phones and disclose any known damage before handover."
            ],
            "expected_outcome": (
                "The intact phone is prepared for an appropriate local e-waste "
                "handover; no recycler is verified by this guide."
            ),
            "safety_requirements": [
                "A reset does not independently verify secure data erasure.",
                "Do not hand over passwords, unlock codes or one-time passcodes."
            ],
            "stop_conditions": [
                "Do not perform user-led preparation on a swollen, leaking, hot, wet or smoking phone.",
                "Do not open the phone or remove an internal battery."
            ]
        }
    },
    "laptop": {
        "recycling": {
            "id": "LAP_RECYCLING_PREP_01",
            "pathway_type": "recycling",
            "title": "Prepare a laptop for responsible recycling",
            "issue": "Preparing an unwanted laptop for authorised handover",
            "description": (
                "Prepare only an intact, cool, dry laptop for handover; do not "
                "dismantle it for material extraction."
            ),
            "difficulty": "Beginner",
            "estimated_time": "20-40 minutes",
            "tools": ["A separate backup destination, if needed"],
            "materials": ["Laptop and detachable accessories"],
            "steps": [
                "Check that the laptop is cool, dry and has no swelling, leakage, smoke or exposed damage. If not, stop and follow professional handover guidance.",
                "Back up important files, sign out of accounts and use the manufacturer's preparation instructions for data sanitisation.",
                "Remove only external accessories or removable cards designed to detach without opening the case.",
                "Do not remove internal storage or the battery unless a qualified provider is doing so; a factory reset is not proof of secure erasure.",
                "Confirm that a locally authorised e-waste facility accepts laptops and ask how it handles batteries and storage media."
            ],
            "expected_outcome": (
                "The intact laptop is prepared for an appropriate local e-waste "
                "handover; no recycler is verified by this guide."
            ),
            "safety_requirements": [
                "Keep storage privacy and battery condition in mind during handover.",
                "Do not share passwords, unlock codes or one-time passcodes."
            ],
            "stop_conditions": [
                "Do not perform user-led preparation on a swollen, leaking, hot, wet or smoking laptop.",
                "Do not open the power adapter, case or internal battery compartment."
            ]
        }
    }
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


def _tutorial_matches_device(tutorial, device_type):
    declared_types = []
    for key in ("device_type", "device_types", "compatible_device_types"):
        value = tutorial.get(key)
        if isinstance(value, str):
            declared_types.append(value)
        elif isinstance(value, list):
            declared_types.extend(value)
    return not declared_types or any(
        _normalize(value) == device_type for value in declared_types
    )


def _matches_outcome(tutorial, intended_outcome):
    requested = _normalize(intended_outcome)
    requested = {
        "component recovery": "component reuse",
        "responsible recycling": "recycling",
        "responsible_recycling": "recycling"
    }.get(requested, requested)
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


def _canonical_skill_level(skill_level):
    normalized = _normalize(skill_level)
    if normalized in ("beginner", "beginner friendly"):
        return "beginner"
    if normalized in ("intermediate", "advanced"):
        return normalized
    return None


def _tutorial_skill_level(tutorial):
    level = _normalize(
        tutorial.get("skill_level", tutorial.get("difficulty", ""))
    )
    if level in ("beginner", "beginner friendly"):
        return "beginner"
    if level in ("intermediate", "advanced"):
        return level
    return None


def _additional_pathway_tutorials(device_type, intended_outcome):
    outcome = _normalize(intended_outcome or "")
    device = _normalize(device_type)
    if outcome in ("component recovery", "component reuse"):
        if device == "mobile":
            component_data = load_knowledge_base()["mobile_components"]
            component_names = [
                component["name"] for component in component_data["components"]
            ]
            tutorial = dict(_DEVICE_PATHWAY_GUIDANCE["mobile"]["component reuse"])
            tutorial["component_candidates"] = component_names
            return [tutorial]
        return []

    outcome = {
        "responsible recycling": "recycling",
        "responsible_recycling": "recycling"
    }.get(outcome, outcome)
    return [
        _DEVICE_PATHWAY_GUIDANCE[device][outcome]
    ] if outcome == "recycling" else []


def _repair_recommendation(
    device_type,
    problem,
    skill_level,
    symptom_description,
):
    allowed_problems = _REPAIR_PROBLEMS[device_type]
    if not problem:
        return {
            "tutorials": [],
            "message": "Select a device problem to find matching repair guidance.",
            "problem_options": [
                {"value": value, "label": label}
                for value, label in allowed_problems.items()
            ],
        }

    problem_id = _normalize(problem).replace(" ", "_")
    if problem_id not in allowed_problems:
        raise ValueError(
            f"problem must be a supported {device_type} repair problem."
        )

    problem_label = allowed_problems[problem_id]
    symptom_text = _normalize(symptom_description or "")
    hazardous_symptom = any(
        term in symptom_text for term in _HAZARDOUS_SYMPTOM_TERMS
    )
    professional_only = (
        problem_id in _PROFESSIONAL_ONLY_PROBLEMS or hazardous_symptom
    )

    if professional_only:
        tutorial = {
            "id": f"{device_type.upper()}_REPAIR_PROFESSIONAL_{problem_id}",
            "device_type": device_type,
            "pathway_type": "repair",
            "problem_id": problem_id,
            "issue": problem_label,
            "title": f"Professional repair required: {problem_label}",
            "description": (
                "The selected problem or reported symptom indicates a possible "
                "hazard or internal fault. "
                "This is handover guidance, not a DIY repair tutorial."
            ),
            "what_you_will_learn": (
                "Why this condition should be assessed by a qualified repair "
                "provider and which warning signs to report."
            ),
            "difficulty": "Professional-only",
            "safety_classification": "professional_only",
            "required_skills": ["Qualified repair professional."],
            "estimated_time": "Assessment required",
            "tools": [],
            "materials": [],
            "preparation_safety_checks": [
                "Do not use, charge or handle the item if it is hot, smoking, leaking, swollen, wet or has exposed wiring.",
                "Move away and seek appropriate help if there is smoke, fire, sparking or immediate danger."
            ],
            "steps": [],
            "verification": [
                "Ask the qualified provider to explain the assessment and any repair completed; do not reopen the equipment."
            ],
            "if_problem_persists": (
                "Keep the item out of use and contact the qualified provider "
                "again; do not attempt DIY repair."
            ),
            "expected_outcome": (
                "Avoid further use or repair attempts and arrange qualified "
                "assessment."
            ),
            "safety_requirements": [
                "Do not open, dismantle, charge, puncture, crush or heat a battery.",
                "Do not open a power supply or touch exposed wiring.",
                "Keep away from the item if it is hot, smoking, sparking or leaking."
            ],
            "stop_conditions": [
                "Stop using and handling the device if this condition is present.",
                "For smoke, fire, sparking or immediate danger, move away and contact local emergency services."
            ],
            "professional_repair_necessary": (
                "Use a qualified repair provider. Disclose the selected problem "
                "and symptoms before handover; do not attempt DIY repair."
            ),
        }
        return {
            "tutorials": [tutorial],
            "message": (
                "No verified DIY repair tutorial is available for this "
                "condition. Professional-only guidance is shown; no DIY repair "
                "steps are provided."
            ),
        }

    repair_tutorials = load_repair_tutorials()[device_type]
    matching_problem_tutorials = [
        tutorial for tutorial in repair_tutorials
        if tutorial.get("problem_id") == problem_id
    ]
    matches = matching_problem_tutorials
    if _normalize(skill_level or "") == "beginner":
        matches = [
            tutorial for tutorial in matches
            if tutorial.get("safety_classification") == "beginner_friendly"
        ]
    if not matches:
        if matching_problem_tutorials and skill_level:
            required_levels = sorted({
                tutorial.get("difficulty", "unspecified")
                for tutorial in matching_problem_tutorials
            })
            return {
                "tutorials": [],
                "message": (
                    "No matching tutorial is available for the selected skill "
                    f"level. Available guidance requires: {', '.join(required_levels)}."
                ),
            }
        return {
            "tutorials": [],
            "message": (
                f"No verified matching repair tutorial is currently available "
                f"for {problem_label}. Do not attempt internal repair; seek "
                "qualified advice if the problem persists or safety is uncertain."
            ),
        }

    return {
        "tutorials": matches,
        "message": f"Problem-specific repair guidance for: {problem_label}.",
    }


def recommend_tutorials(
    device_type,
    skill_level=None,
    intended_outcome=None,
    problem=None,
    symptom_description=None,
):
    """Return ranked tutorials, preserving each source tutorial unchanged."""
    device = _normalize(device_type)
    tutorials = [
        tutorial for tutorial in get_tutorials(device)
        if _tutorial_matches_device(tutorial, device)
    ]
    recommendations = tutorials

    if _normalize(intended_outcome or "") == "repair":
        repair_result = _repair_recommendation(
            device,
            problem,
            skill_level,
            symptom_description,
        )
        return {
            "device_type": device,
            **repair_result,
        }

    if intended_outcome:
        recommendations = [
            tutorial
            for tutorial in tutorials
            if _matches_outcome(tutorial, intended_outcome)
        ]
        recommendations.extend(
            _additional_pathway_tutorials(device_type, intended_outcome)
        )

    if _normalize(intended_outcome or "") == "repurpose" and skill_level:
        selected_level = _canonical_skill_level(skill_level)
        if selected_level is None:
            return {
                "device_type": _normalize(device_type),
                "tutorials": [],
                "message": (
                    "Unsupported skill level. Choose Beginner, Intermediate "
                    "or Advanced."
                ),
            }
        recommendations = [
            tutorial for tutorial in recommendations
            if _tutorial_skill_level(tutorial) == selected_level
        ]
        if not recommendations:
            return {
                "device_type": _normalize(device_type),
                "tutorials": [],
                "message": (
                    f"No suitable {device} repurpose tutorial "
                    f"is currently available for the {selected_level.title()} "
                    "skill level."
                ),
            }
    elif skill_level:
        recommendations = sorted(
            recommendations,
            key=lambda tutorial: _skill_rank(tutorial, skill_level),
            reverse=True,
        )

    result = {
        "device_type": device,
        "tutorials": recommendations,
    }
    if not recommendations:
        outcome_text = (
            f" for the intended outcome '{intended_outcome}'"
            if intended_outcome
            else ""
        )
        result["message"] = (
            f"No {device} tutorials matched{outcome_text}. "
            "Try another outcome or device type."
        )
    return result
