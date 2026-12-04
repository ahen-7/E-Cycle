import unittest

from recovery_engine.ewaste_engine import classify_ewaste, get_ewaste_options


class EWasteEngineTests(unittest.TestCase):
    def test_classifies_each_supported_item_type(self):
        expected = {
            "mobile_phone": "Mobile phones",
            "laptop": "Laptops",
            "charger_adapter": "Chargers and adapters",
            "cables_accessories": "Cables and accessories",
            "battery": "Batteries"
        }

        for item_type, title in expected.items():
            with self.subTest(item_type=item_type):
                result = classify_ewaste(item_type)
                self.assertEqual(result["status"], "classified")
                self.assertEqual(result["title"], title)
                self.assertTrue(result["hazards"])
                self.assertTrue(result["safe_handling"])
                self.assertTrue(result["responsible_disposal"])
                self.assertTrue(result["handover_preparation"])
                self.assertIn("does not verify", result["authorisation_notice"])

    def test_swollen_battery_uses_existing_safety_rules_and_clear_prohibitions(self):
        result = classify_ewaste("battery", "swollen")

        self.assertIsNotNone(result["battery_alert"])
        self.assertTrue(
            any(
                warning["id"] == "battery_swelling"
                for warning in result["safety_warnings"]
            )
        )
        do_not_text = " ".join(result["battery_alert"]["do_not"]).lower()
        self.assertIn("do not charge", do_not_text)
        self.assertIn("puncture", do_not_text)
        self.assertIn("household waste", do_not_text)

    def test_leaking_battery_gets_safe_handover_guidance(self):
        result = classify_ewaste("batteries", "leaking")

        self.assertIn("leaking", result["condition_label"].lower())
        self.assertIsNotNone(result["battery_alert"])
        self.assertIn(
            "do not touch leaking material",
            " ".join(result["battery_alert"]["do_not"]).lower()
        )
        self.assertTrue(
            any("qualified battery service" in step.lower()
                for step in result["battery_alert"]["next_steps"])
        )

    def test_user_facing_item_names_and_damaged_battery_are_supported(self):
        self.assertEqual(
            classify_ewaste("Mobile phones")["item_type"],
            "mobile_phone"
        )
        self.assertEqual(
            classify_ewaste("Chargers and adapters")["item_type"],
            "charger_adapter"
        )
        self.assertEqual(
            classify_ewaste("Cables and accessories")["item_type"],
            "cables_accessories"
        )
        result = classify_ewaste("battery", "damaged_battery")
        self.assertIsNotNone(result["battery_alert"])

    def test_invalid_item_type_or_condition_is_rejected(self):
        with self.assertRaises(ValueError):
            classify_ewaste("television")
        with self.assertRaises(ValueError):
            classify_ewaste("laptop", "unknown-condition")

    def test_problem_guidance_is_specific_to_each_item_category(self):
        examples = (
            ("mobile_phone", "phone_cracked_screen", "glass"),
            ("mobile_phone", "phone_data_concerns", "personal data"),
            ("laptop", "laptop_ssd_ram_problems", "storage"),
            ("charger_adapter", "adapter_sparks", "shock"),
            ("cables_accessories", "accessory_exposed_conductors", "conductors"),
            ("battery", "battery_poor_charge_retention", "capacity ageing")
        )

        for item_type, condition, expected_text in examples:
            with self.subTest(item_type=item_type, condition=condition):
                result = classify_ewaste(item_type, condition)
                self.assertIn(
                    expected_text,
                    " ".join(result["possible_issues"]).lower()
                )
                for field in (
                    "hazards",
                    "safe_handling",
                    "repair_reuse",
                    "component_recovery",
                    "responsible_disposal",
                    "next_steps",
                    "avoid",
                    "handover_preparation"
                ):
                    self.assertTrue(result[field], field)

    def test_problem_options_are_category_specific(self):
        categories = get_ewaste_options()["categories"]
        options = {
            category["item_type"]: {
                item["value"] for item in category["problems"]
            }
            for category in categories
        }

        self.assertIn("phone_power_failure", options["mobile_phone"])
        self.assertIn("laptop_fan_problems", options["laptop"])
        self.assertIn("adapter_sparks", options["charger_adapter"])
        self.assertIn(
            "accessory_bent_pins",
            options["cables_accessories"]
        )
        self.assertIn("battery_leaking", options["battery"])
        self.assertNotIn("adapter_sparks", options["mobile_phone"])
        with self.assertRaises(ValueError):
            classify_ewaste("laptop", "adapter_sparks")

    def test_battery_alert_is_conditional_on_battery_hazard(self):
        ordinary_device_heat = classify_ewaste(
            "mobile_phone",
            "phone_overheating"
        )
        adapter_heat = classify_ewaste("charger_adapter", "adapter_overheating")
        battery_heat = classify_ewaste("battery", "battery_overheating")
        battery_smoke = classify_ewaste("battery", "battery_smoking")

        self.assertIsNone(ordinary_device_heat["battery_alert"])
        self.assertIsNone(adapter_heat["battery_alert"])
        self.assertIsNotNone(battery_heat["battery_alert"])
        self.assertIsNotNone(battery_smoke["battery_alert"])


if __name__ == "__main__":
    unittest.main()
