
from recovery_engine.knowledge_loader import load_knowledge_base


def map_fault_to_components(device_type, fault_category):

    knowledge = load_knowledge_base()

    faults = knowledge["fault_knowledge"]["faults"]

    for fault in faults:

        if (
            fault["device_type"] == device_type
            and fault["category"].lower() == fault_category.lower()
        ):

            component_data = (
                knowledge[f"{device_type}_components"]["components"]
            )

            matched_components = []

            for component_id in fault["possible_components"]:

                for component in component_data:

                    if component["id"] == component_id:
                        matched_components.append({
                            "id": component["id"],
                            "name": component["name"],
                            "function": component["function"],
                            "reuse_potential": component["reuse_potential"],
                            "safety_level": component["safety_level"],
                            "inspection_required": component["inspection_required"],
                            "inspection_checks": component["inspection_checks"],
                            "reuse_routes": component["reuse_routes"],
                            "disposal_route": component["disposal_route"]
                        })

            return {
                "fault_category": fault_category,
                "device_type": device_type,
                "inspection_required": fault["inspection_required"],
                "possible_components": matched_components
            }

    return {
        "fault_category": fault_category,
        "device_type": device_type,
        "inspection_required": True,
        "possible_components": [],
        "message": "No matching fault mapping found. Further assessment is required."
    }


if __name__ == "__main__":

    result = map_fault_to_components(
        "laptop",
        "Performance"
    )

    print("Fault Mapping Test")
    print("------------------")
    print("Fault:", result["fault_category"])
    print("Possible components:")

    for component in result["possible_components"]:
        print("-", component["name"])
        print("  Reuse potential:", component["reuse_potential"])
        print("  Inspection required:", component["inspection_required"])
