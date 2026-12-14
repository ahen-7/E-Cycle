
import logging
import time

from recovery_engine.ml_engine import predict_fault
from recovery_engine.recovery_decision import generate_recovery_decision
from recovery_engine.response_generator import generate_detailed_response


logger = logging.getLogger(__name__)


def run_assessment(device_type, symptoms):
    assessment_started = time.perf_counter()

    # Step 1: Run the trained ML model
    ml_result = predict_fault(
        device_type,
        symptoms
    )

    predicted_fault = ml_result["predicted_fault_category"]

    # Step 2: Apply knowledge-based and safety decisions
    decision_started = time.perf_counter()
    decision_result = generate_recovery_decision(
        device_type,
        symptoms,
        predicted_fault
    )
    logger.info(
        "Assessment knowledge and safety timing device_type=%s elapsed_ms=%.2f",
        device_type,
        (time.perf_counter() - decision_started) * 1000,
    )

    # Step 3: Generate the detailed assessment response
    detailed_response = generate_detailed_response(
        device_type,
        symptoms,
        ml_result,
        decision_result
    )

    # Step 4: Preserve the existing assessment structure
    report = {
        "device_type": device_type,
        "reported_symptoms": symptoms,

        "ml_assessment": {
            "predicted_fault_category": predicted_fault,
            "alternative_categories": ml_result["alternative_categories"],
            "similar_cases": ml_result["similar_cases"],
            "evidence_status": ml_result["evidence_status"],
            "training_records": ml_result["training_records"],
            "score_note": ml_result["score_note"]
        },

        "decision_status": decision_result["decision_status"],

        "safety": decision_result["safety"],

        "component_assessment": decision_result["component_assessment"],

        "recovery_pathways": decision_result["recovery_pathways"],

        "next_actions": decision_result["next_actions"],

        # New detailed response
        "detailed_response": detailed_response,

        "assessment_notice": (
            "This is an AI-assisted preliminary assessment. "
            "Predicted faults and component suggestions are not "
            "confirmed diagnoses. Physical inspection may be required."
        )
    }

    logger.info(
        "Assessment total processing time device_type=%s elapsed_ms=%.2f",
        device_type,
        (time.perf_counter() - assessment_started) * 1000,
    )
    return report


if __name__ == "__main__":

    test_cases = [
        (
            "laptop",
            "My laptop is running very slowly"
        ),
        (
            "mobile",
            "My phone battery is draining quickly"
        ),
        (
            "mobile",
            "My phone battery is swollen"
        )
    ]

    for device, symptoms in test_cases:

        result = run_assessment(device, symptoms)

        print("\n" + "=" * 60)
        print("E-CYCLE DETAILED ASSESSMENT TEST")
        print("=" * 60)

        print("Device:", result["device_type"])
        print("Symptoms:", result["reported_symptoms"])

        print("\nPredicted fault:")
        print(
            result["detailed_response"]
            ["predicted_fault"]["category"]
        )

        print("\nProblem explanation:")
        print(
            result["detailed_response"]
            ["problem_overview"]["explanation"]
        )

        print("\nSupporting evidence:")
        print(
            result["detailed_response"]
            ["supporting_evidence"]["summary"]
        )

        print("\nComponents to investigate:")
        for component in result["detailed_response"]["component_insights"]["components"]:
            print("-", component["name"])

        print("\nRecovery summary:")
        print(
            result["detailed_response"]
            ["recovery_insights"]["summary"]
        )

        print("\nDIY recovery blocked:")
        print(
            result["detailed_response"]
            ["recovery_insights"]["diy_recovery_blocked"]
        )
