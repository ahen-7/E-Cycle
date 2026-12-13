"""Rule-based e-waste classification and safe handover guidance."""

from recovery_engine.safety_engine import check_safety


_ITEM_TYPES = {
    "mobile_phone": {
        "aliases": ("mobile phone", "mobile phones", "mobile", "phone", "smartphone"),
        "title": "Mobile phones",
        "hazards": [
            "Phones contain electronic materials and may contain a lithium battery.",
            "The device may retain personal data, accounts or storage media."
        ],
        "safe_handling": [
            "Keep the phone dry and do not crush, bend or open it.",
            "If the battery is swollen, leaking, unusually hot or smoking, stop using and charging the phone and follow the battery warning below."
        ],
        "responsible_disposal": [
            "Use a locally authorised e-waste collection or recycling route; confirm acceptance of phones and batteries with the provider.",
            "If the battery can be separated only by opening the phone, leave that work to a qualified service provider."
        ],
        "next_steps": [
            "If the phone is working and safe, consider repair, reuse or a verified take-back route before recycling.",
            "Use the E-CYCLE Data Privacy module to prepare personal data before handover."
        ],
        "avoid": [
            "Do not put the phone in household rubbish or ordinary mixed recycling.",
            "Do not dismantle the phone or remove a damaged battery yourself."
        ],
        "handover_preparation": [
            "Back up information, sign out of accounts and follow the device maker's handover guidance.",
            "Remove SIM or removable storage only if it can be done without opening the phone or disturbing a damaged battery.",
            "Tell the receiving facility about battery damage; do not claim that a reset proves secure data erasure."
        ],
        "awareness": "Phones combine circuit boards, displays, metals and batteries. Battery and data handling can require separate routes from the rest of the device."
    },
    "laptop": {
        "aliases": ("laptop", "laptops", "notebook computer", "notebook"),
        "title": "Laptops",
        "hazards": [
            "Laptops contain circuit boards, displays and storage devices, and may contain lithium batteries.",
            "The storage device may retain personal or work data."
        ],
        "safe_handling": [
            "Keep the laptop dry and avoid opening the enclosure or power supply.",
            "If a battery is swollen, leaking, unusually hot or smoking, stop using and charging the laptop and follow the battery warning below."
        ],
        "responsible_disposal": [
            "Use a locally authorised electronics recycler or collection route that accepts laptops and batteries.",
            "Ask the receiving provider how it handles storage media and battery-containing devices."
        ],
        "next_steps": [
            "If safe and functional, consider repair or reuse before recycling.",
            "Use the E-CYCLE Data Privacy module before any resale, recycling or component-recovery handover."
        ],
        "avoid": [
            "Do not put the laptop in household rubbish or ordinary mixed recycling.",
            "Do not open a power supply or remove a swollen or damaged battery."
        ],
        "handover_preparation": [
            "Back up important files and sign out of personal accounts before handover.",
            "Do not remove internal storage unless the manufacturer's guidance and your skill level make it safe; use a qualified provider if unsure.",
            "A factory reset is not proof of secure data erasure; arrange an appropriate data-sanitisation route for sensitive storage."
        ],
        "awareness": "Laptop components may have separate reuse, data-destruction and battery-recycling requirements. Storage technology also affects suitable sanitisation methods."
    },
    "charger_adapter": {
        "aliases": (
            "charger",
            "chargers and adapters",
            "charger adapter",
            "adapter",
            "power adapter",
            "power supply"
        ),
        "title": "Chargers and adapters",
        "hazards": [
            "Adapters connect to mains electricity and can present shock or fire risks if damaged.",
            "Some power supplies contain components that should not be opened by users."
        ],
        "safe_handling": [
            "Disconnect by holding the plug or adapter body, not by pulling the cable, if it is safe to do so.",
            "Do not use, open or test an adapter with exposed wires, a cracked case, scorch marks or unusual heat."
        ],
        "responsible_disposal": [
            "Take adapters to an electronics collection or recycling route that explicitly accepts small electrical items.",
            "Keep adapters separate from batteries and follow the collection provider's sorting instructions."
        ],
        "next_steps": [
            "If the adapter is undamaged and compatible, consider reuse through a suitable collection or repair route.",
            "If it is damaged or shows signs of overheating, do not reconnect it; ask an authorised electronics handler how to hand it over."
        ],
        "avoid": [
            "Do not place an adapter in household rubbish or mixed recycling.",
            "Do not cut open, strip or attempt to repair a mains adapter."
        ],
        "handover_preparation": [
            "Disconnect it from the device and mains only when safe.",
            "Keep damaged equipment identifiable and tell the receiving facility about scorch marks, exposed wiring or unusual heat."
        ],
        "awareness": "Chargers contain electrical and electronic parts, and some include transformers or circuit boards. They are handled differently from loose cables and batteries."
    },
    "cables_accessories": {
        "aliases": (
            "cable",
            "cables",
            "accessory",
            "accessories",
            "cables and accessories",
            "peripheral"
        ),
        "title": "Cables and accessories",
        "hazards": [
            "Cables and accessories may contain mixed metals, plastics and small circuit boards.",
            "Some wireless accessories contain built-in rechargeable batteries."
        ],
        "safe_handling": [
            "Keep items dry and do not burn, cut open or strip cables to recover materials.",
            "If an accessory has a swollen, leaking, hot or smoking battery, stop using or charging it and follow the battery warning below."
        ],
        "responsible_disposal": [
            "Use an electronics or cable collection route that accepts the specific item; do not assume ordinary kerbside recycling accepts it.",
            "Separate accessories with built-in batteries only when the product is designed to separate safely; otherwise hand over the complete item."
        ],
        "next_steps": [
            "Sort usable, undamaged cables for reuse and group them by connector type where practical.",
            "Check the collection provider's accepted-item list before travelling."
        ],
        "avoid": [
            "Do not burn cables, strip insulation or place electronic accessories in household rubbish.",
            "Do not force open a wireless accessory to remove its battery."
        ],
        "handover_preparation": [
            "Remove personal storage media or accessories only when they are designed to detach safely.",
            "Identify any built-in battery or visible damage to the receiving facility."
        ],
        "awareness": "Cable insulation, metal conductors and electronic accessories use different materials. Wireless accessories may also need battery-specific handling."
    },
    "battery": {
        "aliases": ("battery", "batteries", "loose battery", "rechargeable battery"),
        "title": "Batteries",
        "hazards": [
            "Battery chemistries differ; rechargeable lithium batteries can short, overheat or ignite if damaged or mishandled.",
            "Leaking batteries may expose people to corrosive or otherwise harmful substances."
        ],
        "safe_handling": [
            "Keep batteries away from heat, moisture and metal objects that could bridge terminals.",
            "Use a battery-specific collection route and follow that provider's instructions for the battery chemistry and condition."
        ],
        "responsible_disposal": [
            "Take batteries to a locally authorised battery collection or hazardous-waste route that accepts that chemistry and condition.",
            "Do not place batteries in household rubbish or ordinary mixed recycling."
        ],
        "next_steps": [
            "Identify the battery chemistry and whether it is damaged without opening or testing it.",
            "Ask the collection provider how to handle damaged, swollen or leaking batteries before transporting them."
        ],
        "avoid": [
            "Do not charge, use, press, puncture, bend, crush, open or dismantle a damaged battery.",
            "Do not put a damaged or leaking battery in household waste, a standard parcel or an unapproved collection bin."
        ],
        "handover_preparation": [
            "Keep the battery and its condition identifiable; do not conceal damage.",
            "Do not transport a hot, smoking or actively leaking battery yourself; move away and seek qualified or emergency guidance."
        ],
        "awareness": "Different battery chemistries and conditions require different collection and recycling processes. A route that accepts ordinary batteries may not accept damaged lithium batteries."
    }
}

_ITEM_RECOVERY = {
    "mobile_phone": {
        "repair_reuse": [
            "A qualified repairer can assess repair or continued reuse if the phone and battery are safe.",
            "Do not attempt internal repair or battery removal yourself."
        ],
        "component_recovery": [
            "A qualified e-waste service may assess recoverable parts; leave internal disassembly to them."
        ]
    },
    "laptop": {
        "repair_reuse": [
            "A qualified repairer can assess repair, reuse or a safe operating-system recovery.",
            "Do not open the power supply or work near a swollen or damaged battery."
        ],
        "component_recovery": [
            "A qualified recovery service can assess storage, memory and other reusable parts, while protecting personal data."
        ]
    },
    "charger_adapter": {
        "repair_reuse": [
            "Reuse only an undamaged, compatible adapter; any repair should be assessed by a qualified provider."
        ],
        "component_recovery": [
            "Small electronic parts can be assessed by an e-waste processor; do not open the adapter to recover them."
        ]
    },
    "cables_accessories": {
        "repair_reuse": [
            "An undamaged cable or accessory may be reused if its connector and compatibility are known.",
            "A qualified repairer can assess repair; do not strip or splice a damaged cable."
        ],
        "component_recovery": [
            "Collection facilities may recover metals and plastics through suitable processing; do not dismantle items at home."
        ]
    },
    "battery": {
        "repair_reuse": [
            "Only consider reuse if a qualified provider has confirmed the battery is safe and suitable.",
            "Do not attempt to repair, open, rebuild or test a damaged battery yourself."
        ],
        "component_recovery": [
            "Battery materials may be recovered through a suitable battery recycling process; never dismantle the battery yourself."
        ]
    }
}


def _recommended_pathway(item_type, problem, problem_label, issue):
    user_preparation = (
        problem == "normal" and item_type == "cables_accessories"
    )
    if user_preparation:
        steps_by_type = {
            "mobile_phone": [
                "Proceed only if the phone is cool, dry and visibly intact, with no swelling, leakage, smoke, exposed wiring or other concern.",
                "Back up important data and prepare accounts using the Data Privacy module; remove only a SIM or memory card designed to detach without opening the phone.",
                "Keep the phone intact. Do not remove its battery or separate internal parts.",
                "Check with a locally authorised e-waste provider that it accepts phones and ask how it handles batteries and storage."
            ],
            "laptop": [
                "Proceed only if the laptop is cool, dry and visibly intact, with no swelling, leakage, smoke, exposed wiring or other concern.",
                "Back up important data and prepare accounts using the Data Privacy module; remove only external accessories or cards designed to detach safely.",
                "Keep the laptop, battery and storage intact. Do not open the case or power adapter.",
                "Check with a locally authorised e-waste provider that it accepts laptops and ask how it handles batteries and storage media."
            ],
            "charger_adapter": [
                "Proceed only if the adapter, casing, plug and cable are intact, cool and dry, with no fraying, exposed wire, sparks or unusual smell.",
                "Disconnect it from the mains only if that can be done without touching a damaged or exposed area.",
                "Keep the adapter intact and separate from loose cables and batteries; do not open it or recover materials at home.",
                "Use an authorised electronics collection route that explicitly accepts small electrical items."
            ],
            "cables_accessories": [
                "Proceed only with an intact, cool, dry item that has no frayed insulation, exposed conductors, corrosion, damaged connector or battery warning signs.",
                "Disconnect it from equipment if safe; sort intact cables by connector type, label the group if useful and keep electronic accessories separate from loose batteries.",
                "Remove only parts specifically designed to detach without tools. Do not cut, strip, burn or open the item.",
                "Check that an authorised electronics or cable collection route accepts the sorted item."
            ]
        }
        return {
            "type": "safe_user_led_preparation",
            "title": "Safe user-led preparation",
            "reason": (
                "No specific problem was selected. This is conditional preparation guidance, "
                "not confirmation that the item is safe or defect-free."
            ),
            "steps": steps_by_type[item_type],
            "what_not_to_do": [
                "Do not dismantle electronics, open power supplies, extract raw materials or attempt chemical recycling.",
                "Do not cut or strip cable insulation to recover conductors.",
                "Do not use household rubbish or ordinary mixed recycling for e-waste.",
                "Stop and switch to professional handover guidance if any damage, heat, moisture, exposed wiring or battery concern is found."
            ],
            "temporary_storage": [
                "Keep only visibly intact items dry, cool and away from damage while arranging handover."
            ],
            "recoverable_materials": [
                "Recyclers may recover suitable metals, plastics and electronic components using appropriate processes; this does not mean they should be separated at home."
            ],
            "recycling_handover": [
                "Confirm accepted item types and local authorisation directly with the receiving facility; this guide does not verify or endorse a recycler."
            ]
        }

    professional_problems = {
        "battery_damaged",
        "battery_swollen",
        "battery_leaking",
        "battery_overheating",
        "battery_smoking",
        "phone_water_damage",
        "laptop_water_damage",
        "phone_overheating",
        "laptop_overheating",
        "adapter_frayed_cable",
        "adapter_exposed_wires",
        "adapter_damaged_connector",
        "adapter_overheating",
        "adapter_sparks",
        "adapter_damaged_casing",
        "accessory_frayed_insulation",
        "accessory_exposed_conductors",
        "item_hazard"
    }
    professional = (
        problem in professional_problems
        or problem in _BATTERY_PROBLEM_LABELS
        or item_type == "charger_adapter" and problem != "normal"
    )
    if not professional:
        if problem in ("phone_cracked_screen", "laptop_display_damage"):
            reason = (
                "A cracked display can have sharp edges. No battery or "
                "electrical hazard was selected, but the device is not inspected."
            )
            steps = [
                "Avoid touching loose glass or pressing the damaged display.",
                "Identify the device externally and note the damage; do not open the screen or device.",
                "Arrange a qualified repair assessment or e-waste handover. Stop if heat, swelling, smoke or exposed wiring is noticed."
            ]
            storage = [
                "Keep it powered off and undisturbed in a dry place if safe to move; avoid pressure on the screen."
            ]
        elif problem == "accessory_not_working":
            reason = (
                "No visible damage was selected, but an internal fault cannot "
                "be ruled out from the reported keyboard, mouse or accessory symptom."
            )
            steps = [
                "Disconnect it from equipment if safe and identify its make/model externally.",
                "Limit checks to its exterior and detachable connectors; do not open or electrically test it.",
                "Ask a repair or e-waste provider about repair, reuse or collection. Stop if heat, smoke, smell or exposed wiring appears."
            ]
            storage = [
                "Keep it disconnected, dry and undisturbed. If it contains a built-in battery, leave it intact and ask the receiving provider for instructions."
            ]
        elif item_type == "battery":
            reason = (
                "Battery chemistry and condition are not established. Do not "
                "assume a battery is safe based on appearance or category."
            )
            steps = [
                "Identify the battery label or chemistry externally without opening or testing it.",
                "Do not remove or alter the battery; ask a battery collection provider how to prepare it.",
                "Stop and seek professional handling if it is damaged, hot, swollen, leaking, smoking or uncertain."
            ]
            storage = [
                "Follow the battery collection provider's instructions. Do not move a hot, leaking, smoking or swollen battery without qualified direction."
            ]
        else:
            reason = (
                "The selected condition is not by itself a confirmed hazard, "
                "but the item is not inspected and safe handling is not established."
            )
            steps = [
                "Limit handling to external identification and a visual check from a safe distance.",
                "Do not repair, open or dismantle the item; record the selected condition.",
                "Ask a qualified repair or e-waste provider about the next step. Stop if heat, moisture, smoke, odour or exposed wiring is noticed."
            ]
            storage = [
                "Keep it dry and undisturbed only if cool and safe to move. Ask a provider for advice if uncertain."
            ]

        return {
            "type": "cautious_handling",
            "title": "Cautious Handling",
            "reason": reason,
            "steps": steps,
            "what_not_to_do": list(issue["avoid"]) + [
                "Do not dismantle the item or attempt home-based material extraction.",
                "Do not put e-waste in household rubbish or ordinary mixed recycling."
            ],
            "temporary_storage": storage,
            "recoverable_materials": [
                "A qualified provider can assess recoverable materials; do not remove components yourself."
            ],
            "recycling_handover": [
                "Ask a locally authorised e-waste provider whether it accepts this item and condition; this guide does not verify a recycler."
            ]
        }

    problem_text = " ".join(
        [problem_label, *issue["possible_issues"], *issue["hazards"]]
    ).casefold()
    if item_type == "battery" or problem in _BATTERY_PROBLEM_LABELS:
        reason = (
            "Battery recycling requires chemistry- and condition-appropriate handling. "
            "Use a qualified battery or hazardous-waste route."
        )
        steps = [
            "Stop using and charging the battery; do not test it to confirm a fault.",
            "Keep people away and do not touch, remove or move a hot, smoking, leaking or swollen battery.",
            "Contact a qualified battery service provider or local hazardous-waste authority and disclose the exact condition before any handover.",
            "If it is smoking or burning, move away and contact emergency services."
        ]
        storage = [
            "Do not transport a hot, smoking or leaking battery. For a cool damaged battery, ask the qualified receiving provider for specific temporary storage and transfer instructions before moving it."
        ]
    elif any(term in problem_text for term in (
        "water", "liquid", "wet", "damp"
    )):
        reason = (
            "Liquid exposure can affect internal circuits and batteries even "
            "when the exterior appears dry; safety cannot be confirmed visually."
        )
        steps = [
            "Stop using the device. Disconnect external power only if it is safe to do so.",
            "Keep it switched off; do not power it on to test whether it works.",
            "Arrange assessment or handover through a qualified electronics service and disclose the liquid exposure."
        ]
        storage = [
            "Keep the unpowered item in a dry place only if it is cool and safe to move; if it is hot, smoking or visibly battery-damaged, move away and seek qualified guidance."
        ]
    elif item_type == "charger_adapter" or any(term in problem_text for term in (
        "wire", "conductor", "sparks", "overheat", "frayed", "electrical"
    )):
        reason = (
            "The selected condition can expose live conductors or indicate an "
            "electrical fault with shock or fire risk."
        )
        steps = [
            "Stop using the item and keep people away from exposed or damaged areas.",
            "Disconnect from mains power only if safe without touching damaged wiring; otherwise move away and get qualified help.",
            "Do not reconnect or test it. Tell the receiving qualified electronics handler exactly what was observed."
        ]
        storage = [
            "Do not handle or move an item that is sparking, hot, smoking or still connected unsafely. Ask a qualified handler how it should be isolated and handed over."
        ]
    else:
        reason = (
            "The selected condition indicates damage or a possible internal "
            "hazard that cannot be assessed safely from this classification."
        )
        steps = [
            "Stop using the item and disconnect external power only if safe.",
            "Do not open, test or dismantle it; seek qualified assessment.",
            "Tell the receiving service or authorised e-waste provider the selected condition and any visible signs."
        ]
        storage = [
            "If it is cool and safe to move, keep it dry and undisturbed while arranging qualified advice. Do not move it if hot, smoking, leaking or electrically unsafe."
        ]

    return {
        "type": "professional_handover",
        "title": "Professional handover required",
        "reason": reason,
        "steps": steps,
        "what_not_to_do": list(issue["avoid"]) + [
            "Do not put e-waste or batteries in household rubbish or ordinary mixed recycling.",
            "Do not open hazardous components or attempt home-based material extraction."
        ],
        "temporary_storage": storage,
        "recoverable_materials": [
            "A qualified recovery or recycling provider can assess materials after safe inspection; do not dismantle the item to retrieve them."
        ],
        "recycling_handover": [
            "Contact a locally authorised specialist or e-waste facility that accepts this item and condition before transport.",
            "Disclose the selected problem and follow the receiving provider's specific packaging, storage and transfer directions."
        ]
    }


_PROBLEM_OPTIONS = {
    "mobile_phone": [
        ("normal", "No specific problem reported"),
        ("damaged", "Other visible damage"),
        ("phone_power_failure", "Power failure"),
        ("phone_cracked_screen", "Cracked screen"),
        ("phone_water_damage", "Water damage"),
        ("phone_charging_port_failure", "Charging port failure"),
        ("phone_camera_speaker_failure", "Camera or speaker failure"),
        ("phone_overheating", "Overheating"),
        ("phone_data_concerns", "Data concerns"),
        ("battery_damaged", "Damaged battery"),
        ("battery_swollen", "Swollen battery"),
        ("battery_leaking", "Leaking battery"),
        ("battery_overheating", "Overheating battery"),
        ("battery_smoking", "Smoking battery or device")
    ],
    "laptop": [
        ("normal", "No specific problem reported"),
        ("damaged", "Other visible damage"),
        ("laptop_boot_failure", "Boot failure"),
        ("laptop_display_damage", "Display damage"),
        ("laptop_keyboard_failure", "Keyboard failure"),
        ("laptop_fan_problems", "Fan problems"),
        ("laptop_overheating", "Overheating"),
        ("laptop_water_damage", "Water damage"),
        ("laptop_charging_issues", "Charging issues"),
        ("laptop_ssd_ram_problems", "SSD or RAM problems"),
        ("battery_damaged", "Damaged battery"),
        ("battery_swollen", "Swollen battery"),
        ("battery_leaking", "Leaking battery"),
        ("battery_overheating", "Overheating battery"),
        ("battery_smoking", "Smoking battery or device")
    ],
    "charger_adapter": [
        ("normal", "No specific problem reported"),
        ("damaged", "Other visible damage"),
        ("adapter_frayed_cable", "Frayed cable"),
        ("adapter_exposed_wires", "Exposed wires"),
        ("adapter_damaged_connector", "Damaged connector"),
        ("adapter_overheating", "Overheating"),
        ("adapter_sparks", "Sparks"),
        ("adapter_damaged_casing", "Damaged casing")
    ],
    "cables_accessories": [
        ("normal", "No specific problem reported"),
        ("damaged", "Other visible damage"),
        ("accessory_not_working", "Keyboard, mouse or accessory not working (no visible damage)"),
        ("accessory_broken_connector", "Broken connector"),
        ("accessory_frayed_insulation", "Frayed insulation"),
        ("accessory_exposed_conductors", "Exposed conductors"),
        ("accessory_bent_pins", "Bent pins"),
        ("accessory_corrosion", "Corrosion"),
        ("battery_damaged", "Damaged built-in battery"),
        ("battery_swollen", "Swollen built-in battery"),
        ("battery_leaking", "Leaking built-in battery"),
        ("battery_overheating", "Overheating built-in battery"),
        ("battery_smoking", "Smoking built-in battery or device")
    ],
    "battery": [
        ("normal", "No specific problem reported"),
        ("battery_damaged", "Physical damage"),
        ("battery_swollen", "Swelling"),
        ("battery_leaking", "Leaking battery (leakage)"),
        ("battery_overheating", "Overheating"),
        ("battery_poor_charge_retention", "Poor charge retention"),
        ("battery_smoking", "Smoking")
    ]
}


def _problem(possible_issues, hazards=(), safe_handling=(), repair_reuse=(),
             component_recovery=(), responsible_disposal=(), next_steps=(),
             avoid=(), handover_preparation=()):
    return {
        "possible_issues": [possible_issues],
        "hazards": list(hazards),
        "safe_handling": list(safe_handling),
        "repair_reuse": list(repair_reuse),
        "component_recovery": list(component_recovery),
        "responsible_disposal": list(responsible_disposal),
        "next_steps": list(next_steps),
        "avoid": list(avoid),
        "handover_preparation": list(handover_preparation)
    }


_PROBLEM_GUIDANCE = {
    "phone_power_failure": _problem(
        "Possible causes include a depleted battery, charging equipment, software or an internal fault; this symptom does not confirm a diagnosis.",
        ("Repeated attempts to power or charge a damaged or hot device may increase risk.",),
        ("Stop if the phone becomes unusually hot, swollen, wet or emits an odour.",),
        ("A qualified repairer can check power and charging systems before deciding whether repair or reuse is suitable.",),
        next_steps=("Have a repairer assess the phone and charger separately if either shows damage.",),
        avoid=("Do not open the phone or repeatedly force it to start.",)
    ),
    "phone_cracked_screen": _problem(
        "Possible issues include damaged glass, display layers or touch circuitry; the visible crack does not establish the full extent of damage.",
        ("Broken glass can cut skin; internal battery damage may not be visible.",),
        ("Avoid touching loose glass and keep the phone away from children.",),
        ("A qualified repairer can assess screen replacement and whether the phone remains reusable.",),
        component_recovery=("A recovery provider can assess other parts only after safe professional inspection.",),
        next_steps=("Arrange a screen assessment; stop use if the phone is hot, bent or the battery looks damaged.",),
        avoid=("Do not press the cracked area or peel away glass.",)
    ),
    "phone_water_damage": _problem(
        "Possible issues include moisture affecting connectors or circuits; appearance alone cannot confirm internal condition.",
        ("Powering a wet device can cause further damage or an electrical hazard.",),
        ("If safe, disconnect external power and leave the phone switched off for qualified assessment.",),
        ("A qualified repairer can assess repair after liquid exposure; do not assume the phone is safe because it appears dry.",),
        next_steps=("Seek qualified assessment before powering or charging it.",),
        avoid=("Do not charge, switch on to test, use heat or open the phone.",)
    ),
    "phone_charging_port_failure": _problem(
        "Possible causes include cable or adapter damage, connector wear, debris or an internal charging fault; this is not a confirmed diagnosis.",
        ("A damaged port or cable can heat up or short.",),
        ("Stop charging if the connector is loose, hot, scorched or sparking.",),
        ("A repairer can inspect the port and compatible charging equipment.",),
        next_steps=("Have the port and adapter assessed if visible damage or abnormal heat is present.",),
        avoid=("Do not insert metal objects, scrape the port or force a connector.",)
    ),
    "phone_camera_speaker_failure": _problem(
        "Possible causes include settings, software, obstruction or a damaged module; this symptom does not confirm a failed component.",
        ("There may be internal damage if the problem followed a drop or liquid exposure.",),
        ("Keep the phone dry and avoid opening it for inspection.",),
        ("A qualified repairer can assess whether the camera or speaker can be repaired or replaced.",),
        component_recovery=("Other modules may be recoverable only after professional inspection.",),
        next_steps=("Describe when the failure started and whether the phone was dropped or exposed to liquid.",),
        avoid=("Do not dismantle the phone or probe openings.",)
    ),
    "phone_overheating": _problem(
        "Possible causes include heavy use, charging equipment, environment, battery condition or an internal fault; the symptom does not identify a cause.",
        ("Unusual heat can indicate a battery or electrical hazard.",),
        ("Stop using and charging an unusually hot phone; let a qualified service provider assess it.",),
        ("Reuse should wait until the source of unusual heat has been professionally assessed.",),
        next_steps=("If heat is severe, the case is swelling, or there is smoke, move away and seek qualified or emergency help.",),
        avoid=("Do not place it in a freezer or water, cover it, open it or continue charging.",)
    ),
    "phone_data_concerns": _problem(
        "Data concerns may involve personal data in accounts, local files, removable storage or cloud synchronisation; selecting this option does not assess what data remains.",
        ("Personal information may be exposed during repair, resale or recycling.",),
        ("Keep account credentials private and use the E-CYCLE Data Privacy module before handover.",),
        ("A repair may be possible without sharing passwords; ask the service provider about privacy-preserving diagnostics.",),
        next_steps=("Back up important data and sign out of personal accounts where appropriate.",),
        avoid=("Do not share passwords, unlock codes or one-time passcodes.",),
        handover_preparation=("A factory reset is not proof of secure data erasure; ask for an appropriate sanitisation route if needed.",)
    ),
    "laptop_boot_failure": _problem(
        "Possible causes include power, battery, firmware, operating-system, storage or memory issues; a failed boot does not identify the cause.",
        ("Repeated power attempts may worsen an electrical fault or expose storage data.",),
        ("Disconnect external power if there is heat, liquid damage, smoke or visible electrical damage.",),
        ("A qualified repairer can assess the system and preserve storage data where needed.",),
        component_recovery=("Storage and memory may be assessed for reuse only after compatibility, condition and data checks.",),
        next_steps=("Describe any recent drop, liquid exposure, unusual sound or power symptom to a qualified repairer.",),
        avoid=("Do not open a power supply or repeatedly force restarts.",)
    ),
    "laptop_display_damage": _problem(
        "Possible issues include damaged panel, hinge or display connection; the visible damage does not confirm internal condition.",
        ("Cracked panels may have sharp edges; a drop may also affect the battery.",),
        ("Avoid touching broken glass and stop using the laptop if it is bent, unusually hot or has a damaged battery.",),
        ("A qualified repairer can assess the display and whether repair or reuse is practical.",),
        component_recovery=("Other parts require professional inspection before recovery.",),
        next_steps=("Keep the laptop powered off if it has impact damage or signs of battery damage.",),
        avoid=("Do not press the damaged panel or open the screen assembly.",)
    ),
    "laptop_keyboard_failure": _problem(
        "Possible causes include key wear, settings, software or liquid exposure; this symptom does not confirm a failed keyboard.",
        ("Liquid exposure can affect internal power circuits and the battery.",),
        ("If liquid was involved, power down and disconnect external power if safe; seek qualified assessment.",),
        ("A repairer can assess keyboard repair or replacement.",),
        next_steps=("Report liquid exposure and any power or heat symptoms to the repairer.",),
        avoid=("Do not pour cleaning liquids into the keyboard or pry keys off.",)
    ),
    "laptop_fan_problems": _problem(
        "Possible causes include blocked vents, dust, fan wear or software load; a sound alone does not confirm a failed fan.",
        ("Poor cooling can lead to overheating and possible battery or component damage.",),
        ("Keep vents unobstructed and stop using the laptop if it becomes unusually hot or emits smoke.",),
        ("A qualified service provider can assess cooling and fan repair.",),
        component_recovery=("Internal parts should be recovered only after safe professional inspection.",),
        next_steps=("Arrange service if fan noise continues, cooling fails or temperatures are abnormal.",),
        avoid=("Do not open the laptop or insert objects into the vents.",)
    ),
    "laptop_overheating": _problem(
        "Possible causes include workload, blocked airflow, cooling failure, battery condition or another internal fault; this is not a diagnosis.",
        ("Excess heat can signal a fire or battery hazard.",),
        ("Stop using and charging an unusually hot laptop and keep vents clear.",),
        ("Do not return the laptop to use until a qualified provider has assessed a serious or recurring heat issue.",),
        next_steps=("If the battery is swollen or there is smoke, move away and seek qualified or emergency help.",),
        avoid=("Do not cover vents, use water or open the laptop to investigate.",)
    ),
    "laptop_water_damage": _problem(
        "Possible issues include liquid affecting the keyboard, connectors, storage or internal circuits; visible drying does not confirm safety.",
        ("Powering or charging a wet laptop can cause further damage or electrical hazard.",),
        ("Switch it off and disconnect external power only if safe; arrange qualified assessment.",),
        ("Repair and data recovery should be assessed by a qualified provider before further use.",),
        next_steps=("Tell the provider what liquid was involved and whether the laptop was powered.",),
        avoid=("Do not power it on to test, apply heat or open the power supply.",)
    ),
    "laptop_charging_issues": _problem(
        "Possible causes include the outlet, adapter, cable, charging port, battery or internal power system; a symptom does not identify the faulty part.",
        ("Damaged adapters, exposed conductors, sparks or unusual heat can cause shock or fire.",),
        ("Stop using damaged or hot charging equipment; disconnect it only if safe.",),
        ("A qualified repairer can assess the adapter, port and battery without assuming which part failed.",),
        next_steps=("Keep damaged charging equipment separate and report heat, sparks or odour.",),
        avoid=("Do not open the adapter, probe the port or use a visibly damaged charger.",)
    ),
    "laptop_ssd_ram_problems": _problem(
        "Possible causes include storage or memory compatibility, connection, software or component failure; symptoms alone do not confirm an SSD or RAM fault.",
        ("Storage may contain personal data; internal access can expose electrical or battery hazards.",),
        ("Shut down and disconnect power before any qualified inspection; do not open the device if unsure.",),
        ("A qualified provider can test compatible storage or memory and assess repair or reuse.",),
        component_recovery=("SSD and RAM recovery depends on compatibility, condition and data handling; do not assume a part is reusable.",),
        next_steps=("Protect or back up data where accessible and ask the provider about data privacy.",),
        avoid=("Do not force modules, work near a damaged battery or discard storage with personal data unaddressed.",)
    ),
    "adapter_frayed_cable": _problem(
        "Possible causes include wear, pulling or pinching; fraying can expose conductors and does not require further testing to treat as unsafe.",
        ("Mains voltage can cause shock, burns or fire.",),
        ("Stop using it. Disconnect from the outlet only if this can be done without touching exposed wire.",),
        ("Replace it with a compatible, certified adapter or ask a qualified provider; do not splice or tape it for continued use.",),
        next_steps=("Keep it out of service and take it to an electronics collection route.",),
        avoid=("Do not touch exposed wire, reconnect it, cut it open or attempt a repair.",)
    ),
    "adapter_exposed_wires": _problem(
        "Exposed conductors may result from insulation damage; the electrical condition cannot be safely confirmed by appearance.",
        ("There may be a serious shock or fire risk.",),
        ("Do not touch the conductors. Keep others away and disconnect power only if safe without contact.",),
        ("Do not reuse; arrange qualified handling or e-waste collection.",),
        next_steps=("Seek qualified advice if it remains connected or cannot be safely isolated.",),
        avoid=("Do not test, cover by hand, strip, open or reconnect it.",)
    ),
    "adapter_damaged_connector": _problem(
        "Possible causes include impact, wear or a loose internal connection; a damaged connector can overheat.",
        ("A loose or damaged electrical connection can spark or heat.",),
        ("Stop using it if the connector is loose, bent, hot or scorched.",),
        ("Use a compatible replacement or have it assessed by a qualified provider.",),
        next_steps=("Keep it disconnected and arrange an accepted electronics recycling route.",),
        avoid=("Do not bend pins back or force it into a device.",)
    ),
    "adapter_overheating": _problem(
        "Possible causes include overload, incompatibility, damage or an internal fault; heat alone does not confirm a specific failure.",
        ("Unusual adapter heat can precede electrical failure or fire.",),
        ("Stop use and disconnect from mains only if safe; keep it away from flammable materials.",),
        ("Do not reuse until a qualified provider has assessed it; replacement may be safer.",),
        next_steps=("Tell the receiving facility it overheated.",),
        avoid=("Do not open it, cool it with liquid or continue charging.",)
    ),
    "adapter_sparks": _problem(
        "Sparks may indicate arcing, damaged contacts or another electrical fault that can cause shock or fire; do not test to identify the cause.",
        ("Sparking can cause electric shock or fire.",),
        ("Move away and disconnect power only if safe; if there is smoke or fire, contact emergency services.",),
        ("Do not reuse; arrange qualified assessment or safe e-waste handover.",),
        next_steps=("Keep people away and report the sparking to the receiving handler.",),
        avoid=("Do not reconnect, touch the outlet or open the adapter.",)
    ),
    "adapter_damaged_casing": _problem(
        "A cracked or open casing may follow impact or wear and can expose internal electrical parts.",
        ("Exposed internal parts can cause shock or fire.",),
        ("Stop using it and avoid touching openings or exposed components.",),
        ("Replace or have it assessed by a qualified provider; do not attempt casing repair.",),
        next_steps=("Use an electronics collection route that accepts small adapters.",),
        avoid=("Do not open, glue shut or reconnect a casing-damaged adapter.",)
    ),
    "accessory_broken_connector": _problem(
        "Possible causes include wear, impact or pulling; a broken connector can damage the port it is used with.",
        ("Sharp edges or exposed conductors may be present.",),
        ("Disconnect it if safe and avoid using it with a device.",),
        ("An undamaged compatible replacement may be reused; repair suitability depends on the item.",),
        next_steps=("Sort it for an accepted cable/electronics collection route.",),
        avoid=("Do not force it into a port or bend the connector back.",)
    ),
    "accessory_frayed_insulation": _problem(
        "Wear, pinching or pulling may damage insulation; fraying can expose conductors.",
        ("Exposed conductors can cause shock, short circuit or heat.",),
        ("Stop using it and keep it disconnected.",),
        ("Do not reuse a cable with damaged insulation; use an accepted e-waste route.",),
        next_steps=("Keep the damaged cable separate and identify the damage at handover.",),
        avoid=("Do not tape, splice, burn or strip it for material recovery.",)
    ),
    "accessory_exposed_conductors": _problem(
        "Exposed conductors indicate insulation failure or physical damage; no electrical test is needed to treat it as unsafe.",
        ("Conductors may cause shock, short circuit or heat.",),
        ("Do not touch the exposed area; disconnect it from equipment if safe.",),
        ("Do not reuse; arrange a suitable cable or electronics collection.",),
        next_steps=("Keep it away from people and report exposed conductors to the handler.",),
        avoid=("Do not reconnect, strip or attempt a splice.",)
    ),
    "accessory_bent_pins": _problem(
        "Bent pins may result from impact or forced connection and may damage the mating port.",
        ("Pins can break or create a poor electrical connection.",),
        ("Do not force the connector into a device.",),
        ("A compatible replacement is often safer; a qualified repairer can assess reusable accessories.",),
        next_steps=("Keep it separate and check whether the collection route accepts the item.",),
        avoid=("Do not straighten pins with tools or test by forcing a connection.",)
    ),
    "accessory_corrosion": _problem(
        "Corrosion may follow moisture, age or storage conditions; it does not identify the extent of internal damage.",
        ("Corrosion can cause unreliable connections or expose residues.",),
        ("Keep it disconnected and avoid scraping or cleaning unknown deposits.",),
        ("A qualified provider can assess whether repair or reuse is suitable.",),
        next_steps=("Hand it to an electronics collection provider and mention visible corrosion.",),
        avoid=("Do not power it, scrape deposits or use household chemicals.",)
    ),
    "battery_damaged": _problem(
        "Possible causes include impact, puncture, age or internal failure; the battery should not be tested to confirm the cause.",
        ("A damaged battery may short, heat, leak or ignite.",),
        ("Stop use and charging; do not handle or remove the battery.",),
        ("Do not reuse or repair; request qualified battery assessment.",),
        next_steps=("Ask a qualified battery service or hazardous-waste provider for handling instructions.",),
        avoid=("Do not charge, puncture, bend, crush, open or place it in household waste.",),
        handover_preparation=("Tell the receiving provider the battery is damaged and follow its instructions before moving it.",)
    ),
    "battery_swollen": _problem(
        "Swelling may indicate internal battery failure; it is not safe to diagnose by pressing or opening the battery.",
        ("A swollen battery can ignite or release harmful substances if damaged.",),
        ("Stop using and charging it. Keep people away and do not remove or compress it.",),
        ("Do not reuse or attempt repair; seek qualified battery handling.",),
        next_steps=("Contact a qualified battery service provider or local hazardous-waste authority for safe handover advice.",),
        avoid=("Do not press, puncture, bend, crush, open, charge, or put it in household waste.",),
        handover_preparation=("Do not transport it in a standard parcel; ask the receiving provider how to arrange safe transfer.",)
    ),
    "battery_leaking": _problem(
        "Leakage may indicate cell damage or failure; the battery chemistry and exposure risk may not be known.",
        ("Leaked material may be harmful or corrosive.",),
        ("Do not touch, wipe or clean the leak. Keep people away and seek qualified guidance.",),
        ("Do not reuse or repair; use a provider that accepts leaking batteries.",),
        next_steps=("Contact a qualified hazardous-waste or battery service provider before moving it.",),
        avoid=("Do not touch leaked material, add liquids, open the battery or place it in household waste.",),
        handover_preparation=("Tell the provider it is leaking and follow its instructions; do not transport it without advice.",)
    ),
    "battery_overheating": _problem(
        "Possible causes include internal failure, damage, charging conditions or an unsuitable charger; heat does not prove which cause applies.",
        ("An overheating battery may ignite or vent.",),
        ("Stop use and charging. Do not handle a very hot battery; keep people away.",),
        ("Do not reuse until assessed by a qualified battery provider.",),
        next_steps=("If it continues heating, smokes or burns, move away and contact emergency services.",),
        avoid=("Do not cool it with water, put it in a freezer, charge it or open it.",),
        handover_preparation=("Ask a qualified provider how to arrange safe collection before moving it.",)
    ),
    "battery_poor_charge_retention": _problem(
        "Possible causes include normal capacity ageing, charging equipment or battery/device issues; poor charge retention alone is not a confirmed failure.",
        ("A battery that is also hot, swollen, leaking or damaged needs the urgent precautions shown for that condition.",),
        ("Stop using or charging if swelling, leakage, unusual heat or smoke appears.",),
        ("A qualified provider can assess battery health and whether replacement is appropriate.",),
        next_steps=("Do not open the battery; arrange a battery collection route if it is no longer suitable for use.",),
        avoid=("Do not puncture, open or discard it in household waste.",)
    ),
    "battery_smoking": _problem(
        "Smoke may indicate severe battery or electrical failure; the cause cannot be safely diagnosed by inspection.",
        ("Smoke or fire can create immediate danger.",),
        ("Move away, keep others away and do not touch or transport the battery.",),
        ("Do not attempt reuse or repair.",),
        next_steps=("Contact emergency services if there is smoke or fire; seek qualified hazardous-battery guidance after the immediate danger has passed.",),
        avoid=("Do not charge, handle, cover, move, open or place it in a waste container.",),
        handover_preparation=("Do not arrange ordinary handover until a qualified authority says it is safe.",)
    ),
    "item_damaged": _problem(
        "Visible damage can have several causes and may hide electrical, battery or material hazards; it does not confirm a specific fault.",
        ("Damage may expose sharp edges, wiring or internal components.",),
        ("Keep it disconnected and do not open it; seek qualified help if damage exposes internal parts.",),
        ("A qualified provider can assess repair or reuse without assuming the item is safe.",),
        next_steps=("Select a specific visible problem if known, otherwise request an assessment.",),
        avoid=("Do not test, dismantle or continue using visibly damaged electrical equipment.",),
        handover_preparation=("Describe the visible damage to the receiving service or facility.",)
    ),
    "accessory_not_working": _problem(
        "A keyboard, mouse or accessory that does not work may have a connection, setting, wear or internal fault; this selection does not confirm a diagnosis.",
        ("No visible damage was reported, but an internal fault cannot be ruled out from this selection alone.",),
        ("Disconnect it from the device if safe and inspect only its exterior and labels.",),
        ("A repair provider can assess repair or reuse; do not open the accessory.",),
        next_steps=("Record the make/model and symptom, then ask an appropriate repair or e-waste provider about next steps.",),
        avoid=("Do not open, probe, force connectors or continue using it if heat, smoke, smell or exposed wiring appears.",)
    ),
    "item_uncertain": _problem(
        "The condition is unknown or ambiguous, so this guide cannot establish whether the item is safe.",
        ("A hidden battery or electrical issue cannot be ruled out without qualified assessment.",),
        ("Limit handling to external identification and stop if any damage, heat, moisture, odour or exposed wiring is noticed.",),
        next_steps=("Ask a qualified repair or e-waste provider to assess the item before repair, reuse or dismantling.",),
        avoid=("Do not open, test or dismantle the item; do not place it in household waste.",)
    ),
    "item_hazard": _problem(
        "Smoke, a burning smell, exposed wiring or signs of electrical failure may indicate an immediate hazard; this guide cannot diagnose the cause.",
        ("Electric shock, fire or harmful fumes may be possible.",),
        ("Stop using the item, keep people away and move away if there is smoke or active sparking.",),
        next_steps=("Seek qualified help. Contact emergency services if there is fire or active smoke.",),
        avoid=("Do not reconnect, touch exposed wiring, open the item or attempt repair.",)
    )
}


_BATTERY_PROBLEM_LABELS = {
    "battery_damaged": "Damaged battery",
    "battery_swollen": "Swollen battery",
    "battery_leaking": "Leaking battery (leakage)",
    "battery_overheating": "Overheating battery",
    "battery_smoking": "Smoking battery or device"
}

_LEGACY_CONDITIONS = {
    "damaged_battery": "battery_damaged",
    "swollen": "battery_swollen",
    "leaking": "battery_leaking",
    "overheating": "battery_overheating",
    "smoking": "battery_smoking"
}

_UNCERTAIN_CONDITIONS = {
    "unknown",
    "uncertain",
    "ambiguous",
    "not_sure",
    "unsure"
}

_HAZARDOUS_CONDITIONS = {
    "burning_smell",
    "smoke",
    "exposed_wiring",
    "electrical_failure",
    "sparking"
}

_EXTRA_PROBLEM_LABELS = {
    "item_uncertain": "Condition unknown or uncertain",
    "item_hazard": "Possible electrical hazard",
    "accessory_not_working": "Keyboard, mouse or accessory not working (no visible damage)"
}

_SAFETY_ENGINE_PHRASES = {
    "battery_swollen": "battery is swollen",
    "battery_leaking": "battery is leaking",
    "battery_overheating": "battery overheating",
    "battery_smoking": "smoke"
}


def _normalise(value):
    return " ".join(str(value).casefold().replace("_", " ").split())


def _problem_key(value):
    return "_".join(str(value).strip().casefold().replace("-", " ").split())


def get_ewaste_options():
    """Return item categories and their selectable, category-specific problems."""
    return {
        "categories": [
            {
                "item_type": item_type,
                "title": _ITEM_TYPES[item_type]["title"],
                "problems": [
                    {"value": value, "label": label}
                    for value, label in problems
                ]
            }
            for item_type, problems in _PROBLEM_OPTIONS.items()
        ]
    }


def classify_ewaste(item_type, condition="normal"):
    """Return item-specific guidance for a selected problem, without diagnosing."""
    requested_type = _normalise(item_type)
    selected_type = next(
        (
            key
            for key, details in _ITEM_TYPES.items()
            if requested_type == key.replace("_", " ")
            or requested_type in (_normalise(alias) for alias in details["aliases"])
        ),
        None
    )
    if selected_type is None:
        supported_types = ", ".join(
            details["title"] for details in _ITEM_TYPES.values()
        )
        raise ValueError(
            f"Unsupported e-waste item type. Choose one of: {supported_types}."
        )

    requested_problem = _problem_key(condition)
    problem_key = _LEGACY_CONDITIONS.get(requested_problem, requested_problem)
    if requested_problem == "damaged" and selected_type == "battery":
        problem_key = "battery_damaged"
    elif requested_problem in _UNCERTAIN_CONDITIONS:
        problem_key = "item_uncertain"
    elif requested_problem in _HAZARDOUS_CONDITIONS:
        problem_key = "item_hazard"

    allowed_problems = {value for value, _ in _PROBLEM_OPTIONS[selected_type]}
    legacy_battery_problem = problem_key in _BATTERY_PROBLEM_LABELS
    if (
        problem_key not in allowed_problems
        and not legacy_battery_problem
        and problem_key not in _EXTRA_PROBLEM_LABELS
    ):
        raise ValueError(
            f"Problem '{condition}' is not available for {_ITEM_TYPES[selected_type]['title']}."
        )

    problem_labels = dict(_PROBLEM_OPTIONS[selected_type])
    problem_label = (
        problem_labels.get(problem_key)
        or _BATTERY_PROBLEM_LABELS.get(problem_key)
        or _EXTRA_PROBLEM_LABELS.get(problem_key)
        or "No specific problem reported"
    )
    if problem_key == "normal":
        issue = _problem(
            "No problem was reported. This selection does not establish that the item is defect-free."
        )
    else:
        issue = _PROBLEM_GUIDANCE.get(
            problem_key,
            _PROBLEM_GUIDANCE["item_damaged"]
        )

    details = _ITEM_TYPES[selected_type]
    recovery = _ITEM_RECOVERY[selected_type]
    battery_problem = problem_key in _BATTERY_PROBLEM_LABELS
    battery_alert = None
    safety_warnings = []

    if battery_problem:
        battery_alert = {
            "title": f"Extra caution: {problem_label}",
            "do_not": [
                "Do not charge or use the affected item.",
                "Do not press, puncture, bend, crush, open or try to remove the battery.",
                "Do not put a damaged battery in household waste, ordinary recycling or a standard parcel.",
                "Do not touch leaking material or move a hot, smoking or actively leaking battery."
            ],
            "next_steps": [
                "Keep people away and do not handle the battery further.",
                "Contact a qualified battery service provider or local hazardous-waste authority for safe handover instructions.",
                "If there is smoke or fire, move away and contact emergency services."
            ]
        }
        safety_phrase = _SAFETY_ENGINE_PHRASES.get(problem_key)
        if safety_phrase:
            safety_device_type = "laptop" if selected_type == "laptop" else "mobile"
            safety_warnings = check_safety(
                safety_device_type,
                safety_phrase
            )["safety_warnings"]

    recommended_pathway = _recommended_pathway(
        selected_type,
        problem_key,
        problem_label,
        issue
    )

    return {
        "status": "classified",
        "item_type": selected_type,
        "title": details["title"],
        "condition": _normalise(condition),
        "problem": problem_key,
        "condition_label": problem_label,
        "possible_issues": issue["possible_issues"],
        "hazards": details["hazards"] + issue["hazards"],
        "safe_handling": details["safe_handling"] + issue["safe_handling"],
        "recommended_pathway": recommended_pathway,
        "repair_reuse": recovery["repair_reuse"] + issue["repair_reuse"],
        "component_recovery": (
            recovery["component_recovery"] + issue["component_recovery"]
        ),
        "responsible_disposal": (
            details["responsible_disposal"] + issue["responsible_disposal"]
        ),
        "next_steps": details["next_steps"] + issue["next_steps"],
        "avoid": details["avoid"] + issue["avoid"],
        "handover_preparation": (
            details["handover_preparation"] + issue["handover_preparation"]
        ),
        "awareness": details["awareness"],
        "battery_alert": battery_alert,
        "safety_warnings": safety_warnings,
        "authorisation_notice": (
            "This guide does not verify or endorse any recycler. Confirm local "
            "authorisation, accepted item types and damaged-battery procedures "
            "with the relevant local authority or facility before handover."
        )
    }
