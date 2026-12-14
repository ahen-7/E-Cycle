
import logging
import re
import time

from recovery_engine.knowledge_loader import load_knowledge_base
from recovery_engine.ml_engine import (
    USEFUL_SIMILARITY_THRESHOLD,
    WEAK_SIMILARITY_THRESHOLD,
)


logger = logging.getLogger(__name__)


def _normalized_phrase(value):
    return " ".join(re.findall(r"\w+", str(value).casefold()))


def _additional_areas_to_investigate(
    device_type,
    symptoms,
    predicted_fault,
    knowledge,
):
    normalized_symptoms = f" {_normalized_phrase(symptoms)} "
    explanations = knowledge["fault_explanations"]["explanations"]
    explanation_by_category = {
        item["category"].casefold(): item
        for item in explanations
        if device_type in item["device_types"]
    }
    predicted = predicted_fault.casefold()
    areas = []

    for fault in knowledge["fault_knowledge"]["faults"]:
        category = fault["category"]
        if fault["device_type"] != device_type or category.casefold() == predicted:
            continue

        reported_details = []
        first_position = None
        for related_symptom in fault.get("related_symptoms", []):
            normalized_related = _normalized_phrase(related_symptom)
            if not normalized_related:
                continue
            match = re.search(
                re.escape(related_symptom),
                symptoms,
                flags=re.IGNORECASE,
            )
            normalized_match = f" {normalized_related} "
            if match or normalized_match in normalized_symptoms:
                reported_details.append(
                    match.group(0) if match else related_symptom
                )
                position = (
                    match.start()
                    if match
                    else normalized_symptoms.find(normalized_match)
                )
                first_position = (
                    position
                    if first_position is None
                    else min(first_position, position)
                )

        explanation = explanation_by_category.get(category.casefold())
        if not reported_details or explanation is None:
            continue

        areas.append((
            first_position or 0,
            {
                "title": explanation["title"],
                "description": explanation["overview"],
                "reported_details": list(dict.fromkeys(reported_details)),
                "inspection_guidance": explanation.get(
                    "inspection_guidance", []
                ),
            },
        ))

    areas.sort(key=lambda item: item[0])
    return [area for _, area in areas]


def find_fault_explanation(device_type, fault_category, knowledge):
    """
    Retrieve the explanation matching the ML prediction.
    """

    explanations = knowledge["fault_explanations"]["explanations"]

    for item in explanations:
        if (
            device_type in item["device_types"]
            and item["category"].lower() == fault_category.lower()
        ):
            return item

    if fault_category.casefold() == "boot":
        return {
            "category": fault_category,
            "title": "Possible device startup problem",
            "overview": (
                "The device may be having difficulty starting or reaching "
                "its normal screen. The available information does not "
                "identify the cause."
            ),
            "possible_causes": [],
            "indicators": [
                "The device takes longer than usual to start or reach its normal screen."
            ],
            "inspection_guidance": [
                "Note whether the device reaches its normal screen and which actions are delayed.",
                "Arrange qualified inspection if it will not start or shows a safety warning."
            ],
            "limitations": (
                "A startup problem does not identify which part or setting is "
                "responsible. Further checks may be needed."
            )
        }

    return {
        "category": fault_category,
        "title": "No specific fault identified",
        "overview": (
            "The available information does not point clearly to one "
            "specific fault. The reported symptoms can have different causes, "
            "and further assessment may be needed."
        ),
        "possible_causes": [],
        "indicators": [],
        "inspection_guidance": [
            "Consider the reported symptoms separately and note when they occur.",
            "Seek qualified inspection if symptoms persist or safety is uncertain."
        ],
        "limitations": (
            "The available evidence is insufficient to identify a specific "
            "fault or confirm that any component is damaged."
        )
    }


def explain_prediction_evidence(ml_result):

    similar_cases = ml_result["similar_cases"]

    if not similar_cases:
        return {
            "status": "limited_evidence",
            "strength": "weak",
            "summary": (
                "No useful matching descriptions were found. Treat the "
                "possible issue as uncertain and rely on the symptoms you "
                "observed."
            ),
            "similar_cases": []
        }

    best_similarity = max(
        float(case.get("similarity_score", 0))
        for case in similar_cases
    )
    strength = ml_result.get("evidence_strength")
    if strength not in ("weak", "moderate", "useful"):
        if best_similarity < WEAK_SIMILARITY_THRESHOLD:
            strength = "weak"
        elif best_similarity < USEFUL_SIMILARITY_THRESHOLD:
            strength = "moderate"
        else:
            strength = "useful"
    status = (
        "limited_evidence"
        if strength == "weak"
        else "similar_cases_found"
    )

    predicted_category = ml_result["predicted_fault_category"].casefold()
    matching_cases = (
        [
            case for case in similar_cases
            if case["fault_category"].casefold() == predicted_category
        ]
        if predicted_category != "other"
        else []
    )

    if strength == "weak":
        summary = (
            "Only weakly related descriptions were found. They provide "
            "little support for the possible issue, so treat it cautiously."
        )
    elif matching_cases:
        summary = (
            "Some similar descriptions support this as an area to check, "
            "but they do not confirm a fault."
            if strength == "moderate"
            else "Closely related descriptions provide useful context for "
            "this possible issue, but do not confirm a fault."
        )
    else:
        summary = (
            "Related descriptions were found, but they do not directly "
            "support the leading possible issue. Treat the result cautiously."
        )

    return {
        "status": status,
        "strength": strength,
        "summary": summary,
        "similar_cases": similar_cases,
        "interpretation_note": (
            "Related descriptions offer context only; they do not confirm "
            "that your device has a particular fault."
        )
    }


def explain_alternative_predictions(ml_result):

    predicted = ml_result["predicted_fault_category"]

    alternatives = []

    for item in ml_result["alternative_categories"]:

        if item["category"].lower() == predicted.lower():
            continue

        alternatives.append({
            "category": item["category"],
            "classifier_score": item["classifier_score"],
            "explanation": (
                "This category was also considered by the "
                "classification model, but ranked below the "
                "leading prediction."
            )
        })

    return alternatives


def generate_detailed_response(
    device_type,
    symptoms,
    ml_result,
    decision_result
):
    """
    Assemble an evidence-based assessment response.

    ML predictions, knowledge-base explanations, component
    mappings, recovery pathways and safety results are combined.
    """

    response_started = time.perf_counter()
    knowledge_started = time.perf_counter()
    knowledge = load_knowledge_base()
    knowledge_elapsed = time.perf_counter() - knowledge_started

    predicted_fault = ml_result["predicted_fault_category"]

    # 1. Retrieve the explanation for the predicted category
    explanation = find_fault_explanation(
        device_type,
        predicted_fault,
        knowledge
    )

    # 2. Explain the evidence supporting the prediction
    evidence = explain_prediction_evidence(ml_result)

    # 3. Preserve alternative predictions in the existing response contract.
    alternatives = explain_alternative_predictions(ml_result)

    additional_areas = _additional_areas_to_investigate(
        device_type,
        symptoms,
        predicted_fault,
        knowledge,
    )

    # 4. Retrieve mapped components
    component_assessment = decision_result["component_assessment"]

    components = component_assessment.get(
        "possible_components", []
    )

    # 5. Retrieve available recovery pathways
    pathways = decision_result.get("recovery_pathways", [])

    # 6. Apply safety restrictions
    safety = decision_result["safety"]

    safety_warnings = safety.get("safety_warnings", [])

    recovery_blocked = safety.get(
        "blocks_diy_recovery", False
    )

    if recovery_blocked:
        recovery_summary = (
            "A safety restriction has been triggered. "
            "Normal component recovery and DIY activities "
            "must not proceed until the identified hazard "
            "has been appropriately assessed."
        )

        # Safety restrictions take priority over normal guidance.
        components = []
        pathways = []

    elif pathways:
        recovery_summary = (
            "Several possible recovery routes are available "
            "for consideration. Their suitability depends on "
            "physical inspection, component condition and "
            "compatibility."
        )

    else:
        recovery_summary = (
            "No predefined recovery pathway matched this "
            "prediction. Further assessment is needed before "
            "selecting a recovery option."
        )

    # 7. Build understandable component explanations
    component_details = []

    for component in components:
        component_details.append({
            "id": component["id"],
            "name": component["name"],
            "why_relevant": (
                f"{component['name']} is listed in the "
                "knowledge base as a possible component "
                "associated with this fault category."
            ),
            "function": component["function"],
            "reuse_potential": component["reuse_potential"],
            "inspection_required": component["inspection_required"],
            "inspection_checks": component["inspection_checks"],
            "reuse_routes": component["reuse_routes"],
            "disposal_route": component["disposal_route"],
            "safety_level": component["safety_level"],
            "status": "AI suggested - not physically verified"
        })

    # 8. Build practical next-step guidance
    next_steps = []

    if recovery_blocked:
        for warning in safety_warnings:
            next_steps.append({
                "title": warning["title"],
                "action": warning["action"],
                "instructions": warning["instructions"],
                "priority": warning["severity"]
            })

    else:
        next_steps.append({
            "title": "Understand the assessment",
            "description": (
                "Review the possible issue and the symptoms you observed. "
                "Use this assessment as a starting point for further checks."
            )
        })

        if explanation.get("inspection_guidance"):
            next_steps.append({
                "title": "Check the relevant areas",
                "description": (
                    "Use the following inspection guidance "
                    "to understand what still needs checking."
                ),
                "actions": explanation["inspection_guidance"]
            })

        if pathways:
            next_steps.append({
                "title": "Explore recovery options",
                "description": (
                    "Compare the available repair, component "
                    "recovery, repurposing or recycling routes "
                    "before choosing a suitable next step."
                )
            })

    # 9. Assemble the detailed response
    response = {
        "response_version": "1.0",
        "device_type": device_type,
        "reported_symptoms": symptoms,

        "problem_overview": {
            "title": explanation["title"],
            "explanation": explanation["overview"]
        },

        "predicted_fault": {
            "category": predicted_fault,
            "possible_causes": explanation["possible_causes"],
            "observable_indicators": explanation["indicators"]
        },

        "supporting_evidence": evidence,

        "alternative_possibilities": alternatives,

        "additional_areas_to_investigate": additional_areas,

        "component_insights": {
            "inspection_required": component_assessment.get(
                "inspection_required", True
            ),
            "components": component_details,
            "notice": (
                "Suggested components are possible areas for "
                "investigation, not confirmed faulty parts."
            )
        },

        "recovery_insights": {
            "summary": recovery_summary,
            "available_pathways": pathways,
            "diy_recovery_blocked": recovery_blocked
        },

        "safety_assessment": {
            "warnings": safety_warnings,
            "diy_recovery_blocked": recovery_blocked
        },

        "recommended_next_steps": next_steps,

        "what_remains_uncertain": explanation["limitations"],

        "inspection_guidance": explanation.get(
            "inspection_guidance", []
        ),

        "assessment_limitations": [
            "The prediction is based on patterns in the training data.",
            "Similar historical cases provide supporting text evidence, not confirmed diagnoses.",
            "Classifier scores are not calibrated diagnostic confidence probabilities.",
            "Suggested components require appropriate inspection and testing.",
            "No component is considered verified unless it has actually been inspected.",
            "No detected safety warning does not prove that the device is safe to use."
        ],

        "training_information": {
            "training_records": ml_result["training_records"],
            "evidence_status": ml_result["evidence_status"],
            "score_note": ml_result["score_note"]
        }
    }
    logger.info(
        "Assessment response timing device_type=%s knowledge_base_ms=%.2f response_generation_ms=%.2f",
        device_type,
        knowledge_elapsed * 1000,
        (time.perf_counter() - response_started) * 1000,
    )
    return response
