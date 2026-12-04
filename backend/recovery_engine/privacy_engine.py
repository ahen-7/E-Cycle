
PRIVACY_ACTIONS = {
    "repair_handover": {
        "title": "Preparing for repair handover",
        "checklist": [
            {"id": "backup", "task": "Back up important personal data"},
            {"id": "accounts", "task": "Sign out of personal accounts where appropriate"},
            {"id": "screen_lock", "task": "Discuss secure access arrangements with the technician"},
            {"id": "sensitive_data", "task": "Remove or protect sensitive files where practical"}
        ]
    },
    "resale": {
        "title": "Preparing a device for resale",
        "checklist": [
            {"id": "backup", "task": "Back up important personal data"},
            {"id": "accounts", "task": "Sign out and remove linked accounts"},
            {"id": "sanitisation", "task": "Perform device-appropriate data sanitisation"},
            {"id": "verification", "task": "Verify that personal data is no longer accessible"}
        ]
    },
    "recycling": {
        "title": "Preparing a device for recycling",
        "checklist": [
            {"id": "backup", "task": "Back up important personal data"},
            {"id": "accounts", "task": "Remove personal accounts and device locks where appropriate"},
            {"id": "sanitisation", "task": "Sanitise storage using an appropriate method"},
            {"id": "verification", "task": "Verify sanitisation or arrange secure data destruction"}
        ]
    },
    "component_recovery": {
        "title": "Preparing for component recovery",
        "checklist": [
            {"id": "backup", "task": "Back up important personal data if accessible"},
            {"id": "accounts", "task": "Remove personal accounts and device locks where appropriate"},
            {"id": "storage", "task": "Identify storage devices containing personal information"},
            {"id": "sanitisation", "task": "Sanitise or arrange secure destruction of storage media"}
        ]
    }
}


def get_privacy_checklist(action, completed_items=None):

    if action not in PRIVACY_ACTIONS:
        return {
            "status": "invalid_action",
            "message": "The requested privacy action is not supported.",
            "checklist": []
        }

    selected_action = PRIVACY_ACTIONS[action]
    tasks = selected_action["checklist"]

    completed_items = set(completed_items or [])

    valid_ids = {item["id"] for item in tasks}

    # Reject unknown task IDs rather than silently accepting them.
    unknown_ids = completed_items - valid_ids

    if unknown_ids:
        return {
            "status": "invalid_items",
            "message": "One or more checklist item IDs are invalid.",
            "invalid_items": sorted(unknown_ids),
            "checklist": []
        }

    checklist = []

    for item in tasks:
        checklist.append({
            **item,
            "completed": item["id"] in completed_items
        })

    total = len(checklist)
    completed = sum(item["completed"] for item in checklist)

    progress = round((completed / total) * 100) if total else 0

    all_completed = completed == total

    return {
        "action": action,
        "title": selected_action["title"],
        "status": (
            "checklist_complete_user_reported"
            if all_completed else "pending"
        ),
        "progress": {
            "completed": completed,
            "total": total,
            "percentage": progress
        },
        "checklist": checklist,
        "handover_notice": (
            "All checklist items have been marked complete by the user. "
            "This does not independently verify secure data erasure."
        )
    }


if __name__ == "__main__":

    result = get_privacy_checklist(
        "recycling",
        completed_items=["backup", "accounts"]
    )

    print("=" * 50)
    print("E-CYCLE DATA PRIVACY CHECKLIST")
    print("=" * 50)

    print("Action:", result["title"])
    print("Status:", result["status"])

    print(
        "Progress:",
        result["progress"]["completed"],
        "/",
        result["progress"]["total"]
    )

    print("Percentage:", result["progress"]["percentage"], "%")

    for item in result["checklist"]:
        mark = "[DONE]" if item["completed"] else "[PENDING]"
        print(mark, item["task"])

    print("\nNotice:", result["handover_notice"])
