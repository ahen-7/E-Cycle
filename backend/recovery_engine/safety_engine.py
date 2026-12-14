
import re

from recovery_engine.knowledge_loader import load_knowledge_base


KEYWORD_VARIATIONS = {
    "swelling": [
        "swollen", "swelling", "bulging", "bloated",
        "battery puffed", "battery is expanding"
    ],
    "deformation": [
        "deformed", "deformation", "battery distorted"
    ],
    "overheating": [
        "overheating", "overheated", "overheats", "overheat",
        "becomes unusually hot", "become unusually hot",
        "gets unusually hot", "getting unusually hot",
        "is unusually hot", "unusually hot",
        "device is getting hot", "phone is getting hot",
        "laptop is getting hot", "device is too hot",
        "phone is too hot", "laptop is too hot",
        "device is heating up", "phone is heating up",
        "laptop is heating up",
        "hot to the touch", "too hot to touch",
        "heats up unusually", "heating up unusually",
        "runs unusually hot"
    ],
    "battery overheating": [
        "battery overheating",
        "battery is overheating",
        "battery overheated",
        "battery overheats",
        "battery is getting hot",
        "battery getting hot",
        "battery is too hot",
        "battery too hot",
        "battery is hot",
        "battery is unusually hot",
        "battery is hot to the touch",
        "hot battery"
    ],
    "burning smell": [
        "burning smell", "burnt smell",
        "smell of burning", "smells burnt",
        "smoke", "sparks", "catching fire"
    ],
    "water damage": [
        "water damage", "water damaged", "water exposure",
        "exposure to water", "exposed to water",
        "fell into water", "fell in water", "dropped in water",
        "got wet", "became wet"
    ],
    "liquid damage": [
        "liquid damage", "liquid damaged",
        "water spill", "liquid spill", "liquid exposure",
        "exposure to liquid", "exposed to liquid",
        "liquid spilled on the device", "spilled liquid on the device"
    ],
    "water exposure": [
        "water exposure", "exposure to water", "exposed to water",
        "fell into water", "fell in water", "dropped in water",
        "got wet", "became wet"
    ],
    "liquid exposure": [
        "liquid exposure", "exposure to liquid", "exposed to liquid",
        "liquid spilled on the device", "spilled liquid on the device"
    ],
    "exposed wiring": [
        "exposed wiring", "exposed wire", "exposed wires",
        "exposed electrical wiring", "bare wire", "bare wires",
        "exposed conductor"
    ],
    "broken screen": [
        "broken screen", "screen is broken",
        "cracked screen", "screen is cracked",
        "shattered screen"
    ],
    "cracked display": [
        "cracked display", "display is cracked"
    ]
}


def contains_phrase(text, phrase):
    """
    Match a phrase without matching it inside unrelated words.
    """
    pattern = r"(?<!\w)" + re.escape(phrase.lower()) + r"(?!\w)"
    return re.search(pattern, text) is not None


def check_safety(device_type, symptoms):
    """
    Check reported symptoms against E-CYCLE safety rules.

    Safety restrictions take priority over ordinary recovery guidance.
    """

    knowledge = load_knowledge_base()
    rules = knowledge["safety_rules"]["rules"]

    symptom_text = symptoms.lower()
    triggered_rules = []

    for rule in rules:

        if device_type not in rule["applies_to"]:
            continue

        matched_triggers = []

        for trigger in rule["triggers"]:

            variations = KEYWORD_VARIATIONS.get(
                trigger.lower(),
                [trigger.lower()]
            )

            if any(
                contains_phrase(symptom_text, phrase)
                for phrase in variations
            ):
                matched_triggers.append(trigger)

        if matched_triggers:

            triggered_rules.append({
                "id": rule["id"],
                "title": rule["title"],
                "severity": rule["severity"],
                "action": rule["action"],
                "instructions": rule["instructions"],
                "blocks_diy_recovery": rule["blocks_diy_recovery"],
                "matched_triggers": matched_triggers
            })

    severity_order = {
        "critical": 0,
        "high": 1,
        "medium": 2,
        "low": 3
    }

    triggered_rules.sort(
        key=lambda rule: severity_order.get(
            rule["severity"], 4
        )
    )

    blocks_recovery = any(
        rule["blocks_diy_recovery"]
        for rule in triggered_rules
    )

    return {
        "safety_warnings": triggered_rules,
        "blocks_diy_recovery": blocks_recovery
    }


if __name__ == "__main__":

    test_cases = [
        ("mobile", "My phone battery is swollen"),
        ("laptop", "My laptop has water damage"),
        ("mobile", "There is a burning smell from my phone"),
        ("laptop", "My laptop keyboard has stopped working"),
        ("laptop", "My laptop fan is making noise"),
        ("laptop", "My battery is overheating"),
        ("mobile", "My phone screen is cracked")
    ]

    for device, symptoms in test_cases:

        result = check_safety(device, symptoms)

        print("\nDevice:", device)
        print("Symptoms:", symptoms)

        print("Warnings:", [
            warning["title"]
            for warning in result["safety_warnings"]
        ])

        print(
            "DIY recovery blocked:",
            result["blocks_diy_recovery"]
        )
