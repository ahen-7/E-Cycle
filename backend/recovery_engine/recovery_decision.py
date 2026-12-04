from recovery_engine.safety_engine import check_safety
from recovery_engine.fault_mapper import map_fault_to_components
from recovery_engine.pathway_engine import get_recovery_pathways

def generate_recovery_decision(device_type, symptoms, fault_category):

    # 1. Safety check always comes first
    safety_result = check_safety(device_type, symptoms)

    # 2. Identify possible components
    component_result = map_fault_to_components(
        device_type,
        fault_category
    )

    # 3. Retrieve possible recovery pathways
    pathway_result = get_recovery_pathways(
        device_type,
        fault_category
    )

    # 4. Apply safety restrictions
    if safety_result["blocks_diy_recovery"]:

        # Suppress ordinary recovery recommendations
        available_pathways = []

        # Do not suggest component recovery until inspection
        component_result["possible_components"] = []

        decision_status = "safety_restricted"

        next_actions = [
            rule["action"]
            for rule in safety_result["safety_warnings"]
        ]

    else:

        available_pathways = pathway_result["available_pathways"]

        decision_status = "assessment_available"

        next_actions = [
            "Review the possible components and their inspection requirements.",
            "Choose an appropriate recovery pathway after inspection."
        ]

    return {
        "device_type": device_type,
        "reported_symptoms": symptoms,
        "possible_fault_category": fault_category,
        "decision_status": decision_status,
        "safety": safety_result,
        "component_assessment": component_result,
        "recovery_pathways": available_pathways,
        "next_actions": next_actions
    }

if __name__ == "__main__":

    test_cases = [
        (
            "laptop",
            "My laptop is running very slowly",
            "Performance"
        ),
        (
            "mobile",
            "My phone battery is swollen",
            "Power/battery"
        )
    ]

    for device, symptoms, fault in test_cases:

        result = generate_recovery_decision(
            device,
            symptoms,
            fault
        )

        print("\n------------------------------")
        print("Device:", device)
        print("Symptoms:", symptoms)
        print("Fault:", fault)
        print("Status:", result["decision_status"])
        print("DIY blocked:", result["safety"]["blocks_diy_recovery"])
        print("Components:", [
            item["name"]
            for item in result["component_assessment"]["possible_components"]
        ])
        print("Pathways:", [
            item["title"]
            for item in result["recovery_pathways"]
        ])

