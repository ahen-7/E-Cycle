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

_DEVICE_PATHWAY_GUIDANCE = {
    "mobile": {
        "repair": {
            "id": "MOB_REPAIR_SAFE_CHECKS_01",
            "pathway_type": "repair",
            "title": "Safely assess common phone problems",
            "issue": "Charging, performance or unresponsive-control symptoms",
            "description": (
                "Non-invasive checks for a phone that appears safe to use; "
                "symptoms are not a confirmed diagnosis."
            ),
            "difficulty": "Beginner",
            "estimated_time": "15-30 minutes",
            "tools": ["Phone settings", "Undamaged compatible cable and adapter, if needed"],
            "materials": [],
            "steps": [
                "Check that the phone is cool, dry, not swollen and has no exposed or sharp damage. Stop and seek qualified help if any check fails.",
                "Write down the symptom and when it occurs, such as charging, startup, audio or performance. Do not open the phone.",
                "For a software-only issue, save important work, restart using the phone's normal controls and check the manufacturer-provided system and app updates.",
                "For charging symptoms, use only undamaged, compatible equipment and stop immediately if there is heat, sparking, smell or a loose/damaged port.",
                "Recheck the original symptom once. If it persists or the phone needs internal work, arrange qualified repair."
            ],
            "expected_outcome": (
                "A safe initial assessment and a clear decision about whether "
                "qualified repair is needed."
            ),
            "safety_requirements": [
                "Do not charge or use a hot, wet, swollen or visibly damaged phone.",
                "Do not share passwords, unlock codes or one-time passcodes with a repairer."
            ],
            "stop_conditions": [
                "Stop for battery swelling, leakage, unusual heat, smoke, liquid exposure or exposed wiring.",
                "Stop if the checks require opening the phone or removing an internal part."
            ]
        },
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
        "repair": {
            "id": "LAP_REPAIR_SAFE_CHECKS_01",
            "pathway_type": "repair",
            "title": "Safely assess common laptop problems",
            "issue": "Startup, performance or external power symptoms",
            "description": (
                "Non-invasive checks for a laptop that appears safe to use; "
                "symptoms are not a confirmed diagnosis."
            ),
            "difficulty": "Beginner",
            "estimated_time": "15-30 minutes",
            "tools": ["Laptop settings", "Undamaged compatible power adapter, if needed"],
            "materials": [],
            "steps": [
                "Check that the laptop is cool, dry and has no swollen battery, exposed wiring or visible electrical damage. Stop if anything is unsafe.",
                "Record the symptom and when it occurs, such as startup, display, keyboard, fan or charging. Do not open the case or power adapter.",
                "For a software-only issue, save work, restart through the operating system and check system updates and available storage using the installed settings.",
                "For power symptoms, use only an undamaged compatible adapter. Stop immediately for unusual heat, sparks, smell or a damaged connector.",
                "Recheck the original symptom once. If it persists or requires internal work, arrange qualified repair."
            ],
            "expected_outcome": (
                "A safe initial assessment and a clear decision about whether "
                "qualified repair is needed."
            ),
            "safety_requirements": [
                "Keep vents clear and do not use a laptop with a swollen, wet or unusually hot battery.",
                "Do not open a mains power adapter or share account passwords with a technician."
            ],
            "stop_conditions": [
                "Stop for battery swelling, leakage, unusual heat, smoke, liquid exposure, sparks or exposed wiring.",
                "Stop if the checks require opening the laptop or removing an internal part."
            ]
        },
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
    ] if outcome in ("repair", "recycling") else []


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
        recommendations.extend(
            _additional_pathway_tutorials(device_type, intended_outcome)
        )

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
