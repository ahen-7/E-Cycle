
from recovery_engine.knowledge_loader import load_knowledge_base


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
        "title": "Possible issue to investigate",
        "overview": (
            "The available guidance does not explain this possible issue "
            "in detail. More information and appropriate inspection may be "
            "needed before identifying a cause."
        ),
        "possible_causes": [],
        "indicators": [],
        "inspection_guidance": [
            "Review the reported symptoms.",
            "Arrange appropriate inspection before deciding on recovery."
        ],
        "limitations": (
            "The cause has not been confirmed. A qualified inspection may "
            "be needed if the problem continues or safety is uncertain."
        )
    }


def explain_prediction_evidence(ml_result):

    similar_cases = ml_result["similar_cases"]

    if not similar_cases:
        return {
            "status": "limited_evidence",
            "summary": (
                "The system could not find sufficiently similar "
                "text descriptions in its training records. "
                "The predicted category should therefore be "
                "treated cautiously."
            ),
            "similar_cases": []
        }

    matching_cases = [
        case for case in similar_cases
        if case["fault_category"].lower()
        == ml_result["predicted_fault_category"].lower()
    ]

    if matching_cases:
        summary = (
            f"The system retrieved {len(similar_cases)} similar "
            f"historical descriptions. {len(matching_cases)} of "
            "these retrieved cases have the same fault category "
            "as the leading prediction."
        )
    else:
        summary = (
            f"The system retrieved {len(similar_cases)} similar "
            "historical descriptions, but their fault categories "
            "do not match the leading prediction. This makes the "
            "prediction less directly supported by the retrieved examples."
        )

    return {
        "status": ml_result["evidence_status"],
        "summary": summary,
        "similar_cases": similar_cases,
        "interpretation_note": (
            "Similarity scores measure how closely descriptions "
            "match in text. They do not measure the probability "
            "that a device has a particular fault."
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

    knowledge = load_knowledge_base()

    predicted_fault = ml_result["predicted_fault_category"]

    # 1. Retrieve the explanation for the predicted category
    explanation = find_fault_explanation(
        device_type,
        predicted_fault,
        knowledge
    )

    # 2. Explain the evidence supporting the prediction
    evidence = explain_prediction_evidence(ml_result)

    # 3. Explain alternative model predictions
    alternatives = explain_alternative_predictions(ml_result)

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
    return {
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
            "No component is considered verified unless it has actually been inspected."
        ],

        "training_information": {
            "training_records": ml_result["training_records"],
            "evidence_status": ml_result["evidence_status"],
            "score_note": ml_result["score_note"]
        }
    }
