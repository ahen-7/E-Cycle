import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from recovery_engine.assessment_engine import run_assessment
from recovery_engine.fault_mapper import map_fault_to_components
from recovery_engine.knowledge_loader import load_json
from recovery_engine.pathway_engine import get_recovery_pathways
from recovery_engine.response_generator import (
    explain_prediction_evidence,
    find_fault_explanation,
)
from recovery_engine.safety_engine import check_safety


class AssessmentReliabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = {
            "mobile_water": (
                "mobile",
                "My smartphone accidentally fell into water a few days ago. "
                "Initially, it seemed to work normally, but now it randomly "
                "restarts, the charging process is inconsistent, and the "
                "speaker sounds distorted. Sometimes the screen flickers, "
                "especially when the battery level is low. I have tried "
                "restarting the phone, but the issues continue.",
            ),
            "mobile_battery": (
                "mobile",
                "My phone battery drains quickly, the phone overheats and "
                "shuts down unexpectedly.",
            ),
            "laptop_performance": (
                "laptop",
                "My laptop has a very slow startup, applications keep "
                "freezing, and the fan is making a loud noise.",
            ),
            "laptop_input_ports": (
                "laptop",
                "Several keyboard keys are not responding, the touchpad "
                "works intermittently, and USB ports are not detecting devices.",
            ),
        }

    def test_four_multisymptom_assessments_use_supported_knowledge(self):
        results = {
            name: run_assessment(device_type, symptoms)
            for name, (device_type, symptoms) in self.cases.items()
        }

        water = results["mobile_water"]
        self.assertEqual(
            water["ml_assessment"]["predicted_fault_category"], "Other"
        )
        self.assertEqual(
            water["detailed_response"]["problem_overview"]["title"],
            "Mobile symptoms need further assessment",
        )
        self.assertTrue(water["safety"]["blocks_diy_recovery"])
        self.assertTrue(
            any(
                "fell into water" in area["reported_details"]
                for area in water["detailed_response"][
                    "additional_areas_to_investigate"
                ]
            )
        )
        water_titles = {
            area["title"]
            for area in water["detailed_response"][
                "additional_areas_to_investigate"
            ]
        }
        self.assertIn("Mobile speaker or audio problems", water_titles)
        self.assertIn("Mobile display or touchscreen problems", water_titles)
        self.assertEqual(
            water["detailed_response"]["component_insights"]["components"], []
        )

        battery = results["mobile_battery"]
        self.assertEqual(
            battery["ml_assessment"]["predicted_fault_category"], "Power/battery"
        )
        self.assertEqual(
            battery["detailed_response"]["problem_overview"]["title"],
            "Power supply or battery-related problems",
        )
        self.assertIn(
            "device_overheating",
            [warning["id"] for warning in battery["safety"]["safety_warnings"]],
        )

        performance = results["laptop_performance"]
        self.assertEqual(
            performance["ml_assessment"]["predicted_fault_category"], "Performance"
        )
        self.assertEqual(
            performance["detailed_response"]["problem_overview"]["title"],
            "Laptop performance problems",
        )
        self.assertIn(
            "Possible laptop cooling or heat concern",
            [
                area["title"]
                for area in performance["detailed_response"][
                    "additional_areas_to_investigate"
                ]
            ],
        )
        self.assertTrue(
            any(
                component["id"] == "cooling_fan"
                for component in performance["component_assessment"][
                    "possible_components"
                ]
            )
        )

        input_issues = results["laptop_input_ports"]
        self.assertEqual(
            input_issues["ml_assessment"]["predicted_fault_category"],
            "Integrated keyboard",
        )
        self.assertEqual(
            input_issues["detailed_response"]["problem_overview"]["title"],
            "Laptop keyboard input problems",
        )
        additional_titles = {
            area["title"]
            for area in input_issues["detailed_response"][
                "additional_areas_to_investigate"
            ]
        }
        self.assertIn("Laptop touchpad input problems", additional_titles)
        self.assertIn("Laptop port or connector problems", additional_titles)
        self.assertIn(
            "keyboard",
            [
                component["id"]
                for component in input_issues["component_assessment"][
                    "possible_components"
                ]
            ],
        )
        self.assertTrue(
            all(
                component.get("status")
                for component in input_issues["detailed_response"][
                    "component_insights"
                ]["components"]
            )
        )
        for result in results.values():
            self.assertIn(
                "No detected safety warning does not prove that the device is safe to use.",
                result["detailed_response"]["assessment_limitations"],
            )

    def test_liquid_and_overheating_phrases_trigger_proportionate_safety(self):
        liquid_phrases = (
            "My phone fell into water.",
            "My phone got wet.",
            "My device was exposed to liquid.",
        )
        for symptoms in liquid_phrases:
            with self.subTest(symptoms=symptoms):
                result = check_safety("mobile", symptoms)
                warning = next(
                    warning
                    for warning in result["safety_warnings"]
                    if warning["id"] == "liquid_damage"
                )
                self.assertTrue(result["blocks_diy_recovery"])
                self.assertIn("charging", warning["action"].casefold())
                self.assertTrue(
                    any(
                        "Do not switch on" in instruction
                        for instruction in warning["instructions"]
                    )
                )

        overheating_phrases = (
            "The phone overheats.",
            "My phone becomes unusually hot.",
            "The device shuts down because of overheating.",
        )
        for symptoms in overheating_phrases:
            with self.subTest(symptoms=symptoms):
                result = check_safety("mobile", symptoms)
                warning = next(
                    warning
                    for warning in result["safety_warnings"]
                    if warning["id"] == "device_overheating"
                )
                self.assertEqual(warning["severity"], "medium")
                self.assertFalse(result["blocks_diy_recovery"])

    def test_existing_high_risk_hazards_still_block_recovery(self):
        hazardous_cases = (
            ("mobile", "My phone battery is swollen."),
            ("mobile", "My phone battery is hot."),
            ("mobile", "There is a burning smell from my phone."),
            ("laptop", "There is exposed electrical wiring on my laptop."),
            ("laptop", "The laptop overheats and there is smoke."),
            ("mobile", "The phone overheats and has a swollen battery."),
        )
        for device_type, symptoms in hazardous_cases:
            with self.subTest(symptoms=symptoms):
                result = check_safety(device_type, symptoms)
                self.assertTrue(result["blocks_diy_recovery"])
                self.assertTrue(result["safety_warnings"])

    def test_harmless_water_and_heat_mentions_do_not_trigger_warnings(self):
        result = check_safety(
            "mobile",
            "A glass of water and a hot-water bottle are on the table; "
            "the phone is dry and working normally.",
        )
        self.assertEqual(result["safety_warnings"], [])
        self.assertFalse(result["blocks_diy_recovery"])

    def test_unknown_faults_remain_explicitly_uncertain(self):
        explanation = find_fault_explanation(
            "laptop",
            "Unsupported category",
            {"fault_explanations": {"explanations": []}},
        )
        self.assertEqual(explanation["title"], "No specific fault identified")
        self.assertFalse(explanation["possible_causes"])
        self.assertFalse(explanation["indicators"])
        self.assertIn("insufficient", explanation["limitations"])
        self.assertEqual(
            map_fault_to_components("laptop", "Unsupported category")[
                "possible_components"
            ],
            [],
        )

    def test_similarity_strength_uses_existing_corpus_scale(self):
        base_result = {
            "predicted_fault_category": "Performance",
            "similar_cases": [
                {"fault_category": "Performance", "similarity_score": 0.19}
            ],
            "evidence_status": "similar_cases_found",
        }
        weak = explain_prediction_evidence(base_result)
        self.assertEqual(weak["strength"], "weak")
        self.assertEqual(weak["status"], "limited_evidence")
        self.assertIn("weakly related", weak["summary"])

        for score, expected in ((0.30, "moderate"), (0.50, "useful")):
            with self.subTest(score=score):
                result = dict(base_result)
                result["similar_cases"] = [
                    {
                        "fault_category": "Performance",
                        "similarity_score": score,
                    }
                ]
                evidence = explain_prediction_evidence(result)
                self.assertEqual(evidence["strength"], expected)
                self.assertNotIn(str(score), evidence["summary"])

    def test_existing_performance_component_and_pathways_are_preserved(self):
        result = get_recovery_pathways("laptop", "Performance")
        self.assertEqual(
            {pathway["type"] for pathway in result["available_pathways"]},
            {"repair", "repurpose", "recycling"},
        )
        component_ids = {
            component["id"]
            for component in map_fault_to_components("laptop", "Performance")[
                "possible_components"
            ]
        }
        self.assertEqual(component_ids, {"ram", "ssd", "cooling_fan"})

    def test_knowledge_cache_returns_isolated_data_and_reloads_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            knowledge_dir = Path(directory)
            data_file = knowledge_dir / "sample.json"
            data_file.write_text('{"value": 1}', encoding="utf-8")
            with mock.patch(
                "recovery_engine.knowledge_loader.KNOWLEDGE_DIR",
                knowledge_dir,
            ):
                first = load_json("sample.json")
                first["value"] = "mutated by caller"
                second = load_json("sample.json")
                self.assertEqual(second, {"value": 1})

                data_file.write_text(
                    json.dumps({"changed_value": 2}),
                    encoding="utf-8",
                )
                os.utime(data_file, None)
                reloaded = load_json("sample.json")
                self.assertEqual(reloaded, {"changed_value": 2})


if __name__ == "__main__":
    unittest.main()
