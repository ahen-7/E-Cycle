
from recovery_engine.knowledge_loader import load_knowledge_base


def get_recovery_pathways(device_type, fault_category):

    knowledge = load_knowledge_base()

    pathways_data = knowledge["recovery_pathways"]["pathways"]

    for item in pathways_data:

        if (
            device_type in item["device_types"]
            and fault_category.lower() in [
                category.lower()
                for category in item["fault_categories"]
            ]
        ):

            return {
                "device_type": device_type,
                "fault_category": fault_category,
                "available_pathways": item["pathways"]
            }

    return {
        "device_type": device_type,
        "fault_category": fault_category,
        "available_pathways": [],
        "message": "No predefined recovery pathway found. Further assessment is required."
    }


if __name__ == "__main__":

    result = get_recovery_pathways(
        "laptop",
        "Performance"
    )

    print("Recovery Pathway Test")
    print("---------------------")

    for pathway in result["available_pathways"]:

        print("\nType:", pathway["type"])
        print("Title:", pathway["title"])
        print("Description:", pathway["description"])

        if "ideas" in pathway:
            print("Repurposing ideas:")

            for idea in pathway["ideas"]:
                print("-", idea)
