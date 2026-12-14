import unittest
from unittest import mock

from recovery_engine.knowledge_loader import load_knowledge_base
from recovery_engine.response_generator import find_fault_explanation
from recovery_engine.tutorial_engine import get_tutorials, recommend_tutorials


class TutorialEngineTests(unittest.TestCase):
    def test_unmapped_startup_fault_has_plain_language_explanation(self):
        explanation = find_fault_explanation(
            "laptop",
            "Boot",
            {"fault_explanations": {"explanations": []}},
        )

        self.assertEqual(explanation["title"], "Possible device startup problem")
        self.assertIn("starting", explanation["overview"])
        self.assertFalse(explanation["possible_causes"])
        self.assertTrue(explanation["indicators"])
        self.assertNotIn("training data", explanation["overview"].casefold())
        self.assertNotIn("model identified", explanation["overview"].casefold())

    def test_mobile_tutorials_are_loaded_and_preserved(self):
        original = load_knowledge_base()["mobile_tutorials"]["tutorials"]

        self.assertEqual(get_tutorials("mobile"), original)
        result = recommend_tutorials(
            "mobile", skill_level="beginner", intended_outcome="repurpose"
        )
        beginner_tutorials = [
            tutorial for tutorial in original
            if tutorial.get("difficulty", "").casefold() == "beginner"
        ]
        self.assertEqual(result["tutorials"], beginner_tutorials)
        self.assertEqual(result["tutorials"][0]["steps"], original[0]["steps"])
        self.assertEqual(
            result["tutorials"][0]["safety_requirements"],
            original[0]["safety_requirements"],
        )
        self.assertEqual(
            result["tutorials"][0]["stop_conditions"],
            original[0]["stop_conditions"],
        )

        laptop_intermediate = recommend_tutorials(
            "laptop",
            skill_level="intermediate",
            intended_outcome="repurpose",
        )
        self.assertEqual(
            [item["id"] for item in laptop_intermediate["tutorials"]],
            ["LAP_REPURPOSE_SERVER_01"],
        )

    def test_laptop_beginner_component_reuse_ranks_first(self):
        original = load_knowledge_base()["laptop_tutorials"]

        self.assertEqual(get_tutorials("laptop"), original)
        result = recommend_tutorials(
            "laptop",
            skill_level="beginner",
            intended_outcome="component reuse",
        )
        self.assertEqual(
            [tutorial["id"] for tutorial in result["tutorials"]],
            ["LAP_REUSE_SSD_01", "LAP_COMPONENT_RAM_01"],
        )
        self.assertEqual(
            result["tutorials"][0]["tools"], original[1]["tools"]
        )
        self.assertEqual(
            result["tutorials"][0]["safety"], original[1]["safety"]
        )
        self.assertEqual(
            result["tutorials"][0]["steps"], original[1]["steps"]
        )
        self.assertEqual(
            result["tutorials"][0]["stop_conditions"],
            original[1]["stop_conditions"],
        )

    def test_unknown_outcome_returns_message(self):
        result = recommend_tutorials("mobile", intended_outcome="unsupported")

        self.assertEqual(result["tutorials"], [])
        self.assertIn("No mobile tutorials matched", result["message"])

    def test_repurpose_recommendations_are_filtered_by_device_and_skill(self):
        mobile_beginner = recommend_tutorials(
            "mobile",
            skill_level="beginner",
            intended_outcome="repurpose",
        )
        self.assertEqual(
            {
                item.get("id", item.get("tutorial_id"))
                for item in mobile_beginner["tutorials"]
            },
            {"MOB_REPURPOSE_CAMERA_01", "MOB_REPURPOSE_MUSIC_01"},
        )

    def test_repurpose_coverage_exists_for_all_device_and_skill_combinations(self):
        expected = {
            ("mobile", "beginner"): {
                "MOB_REPURPOSE_CAMERA_01",
                "MOB_REPURPOSE_MUSIC_01",
            },
            ("mobile", "intermediate"): {
                "MOB_REPURPOSE_OFFLINE_LEARNING_01",
            },
            ("mobile", "advanced"): {
                "MOB_REPURPOSE_OFFLINE_REFERENCE_01",
            },
            ("laptop", "beginner"): {
                "LAP_REPURPOSE_OFFLINE_STUDY_01",
            },
            ("laptop", "intermediate"): {
                "LAP_REPURPOSE_SERVER_01",
            },
            ("laptop", "advanced"): {
                "LAP_REPURPOSE_VIRTUAL_STUDY_LAB_01",
            },
        }

        for (device_type, skill_level), expected_ids in expected.items():
            with self.subTest(device_type=device_type, skill_level=skill_level):
                result = recommend_tutorials(
                    device_type,
                    skill_level=skill_level,
                    intended_outcome="repurpose",
                )
                tutorials = result["tutorials"]
                actual_ids = {
                    item.get("id", item.get("tutorial_id"))
                    for item in tutorials
                }

                self.assertEqual(actual_ids, expected_ids)
                self.assertTrue(tutorials)
                self.assertTrue(all(
                    item.get("device_type") == device_type
                    and item.get("skill_level", item.get("difficulty", "")).casefold()
                    == skill_level
                    for item in tutorials
                ))

    def test_new_repurpose_tutorials_have_safe_structured_instructions(self):
        tutorial_ids = {
            "MOB_REPURPOSE_OFFLINE_LEARNING_01",
            "MOB_REPURPOSE_OFFLINE_REFERENCE_01",
            "LAP_REPURPOSE_OFFLINE_STUDY_01",
            "LAP_REPURPOSE_VIRTUAL_STUDY_LAB_01",
        }
        tutorials = [
            tutorial
            for device_type in ("mobile", "laptop")
            for tutorial in get_tutorials(device_type)
            if tutorial.get("id", tutorial.get("tutorial_id")) in tutorial_ids
        ]

        self.assertEqual(len(tutorials), len(tutorial_ids))
        for tutorial in tutorials:
            with self.subTest(tutorial_id=tutorial.get("id", tutorial.get("tutorial_id"))):
                self.assertTrue(tutorial["compatibility"])
                self.assertTrue(tutorial["required_skills"])
                self.assertTrue(tutorial["tools"])
                self.assertTrue(tutorial["materials"])
                self.assertTrue(tutorial.get("safety_requirements") or tutorial.get("safety"))
                self.assertTrue(tutorial["preparation_safety_checks"])
                self.assertEqual(
                    [step["step_number"] for step in tutorial["steps"]],
                    list(range(1, len(tutorial["steps"]) + 1)),
                )
                self.assertTrue(all(
                    step["title"]
                    and step["instructions"]
                    and step["completion_criteria"]
                    for step in tutorial["steps"]
                ))
                safety_text = " ".join(
                    tutorial.get("safety_requirements", tutorial.get("safety", []))
                ).casefold()
                self.assertTrue(
                    "do not open" in safety_text
                    or "do not change firmware" in safety_text
                )
                self.assertTrue(tutorial["stop_conditions"])

    def test_declared_incompatible_tutorial_is_not_recommended(self):
        knowledge = {
            "mobile_tutorials": {
                "tutorials": [
                    {
                        "tutorial_id": "MOB_TEST_WRONG_DEVICE",
                        "device_type": "laptop",
                        "pathway_type": "repurpose",
                        "difficulty": "Beginner",
                        "title": "Incompatible laptop project",
                    },
                    {
                        "tutorial_id": "MOB_TEST_COMPATIBLE",
                        "device_type": "mobile",
                        "pathway_type": "repurpose",
                        "difficulty": "Beginner",
                        "title": "Compatible mobile project",
                    },
                ]
            }
        }
        with mock.patch(
            "recovery_engine.tutorial_engine.load_knowledge_base",
            return_value=knowledge,
        ):
            result = recommend_tutorials(
                "mobile",
                skill_level="beginner",
                intended_outcome="repurpose",
            )

        self.assertEqual(
            [item["tutorial_id"] for item in result["tutorials"]],
            ["MOB_TEST_COMPATIBLE"],
        )

    def test_unsupported_repurpose_skill_level_returns_clear_message(self):
        result = recommend_tutorials(
            "mobile",
            skill_level="expert",
            intended_outcome="repurpose",
        )

        self.assertEqual(result["tutorials"], [])
        self.assertIn("Unsupported skill level", result["message"])

    def test_repurpose_tutorials_include_skill_and_project_requirements(self):
        mobile = recommend_tutorials(
            "mobile",
            skill_level="beginner",
            intended_outcome="repurpose",
        )["tutorials"]
        laptop = recommend_tutorials(
            "laptop",
            skill_level="intermediate",
            intended_outcome="repurpose",
        )["tutorials"]

        for tutorial in mobile + laptop:
            self.assertTrue(tutorial.get("required_skills"))
            self.assertTrue(tutorial.get("tools"))
            self.assertIn("materials", tutorial)
            self.assertTrue(
                tutorial.get("safety_requirements") or tutorial.get("safety")
            )
            self.assertTrue(
                tutorial.get("difficulty") or tutorial.get("skill_level")
            )

    def test_all_four_pathways_return_device_guidance_and_preserve_existing(self):
        mobile = {
            outcome: recommend_tutorials(
                "mobile",
                skill_level="beginner",
                intended_outcome=outcome,
                problem="software_performance" if outcome == "repair" else None,
            )["tutorials"]
            for outcome in ("repair", "repurpose", "component reuse", "recycling")
        }
        laptop = {
            outcome: recommend_tutorials(
                "laptop",
                skill_level=(
                    "intermediate" if outcome == "repurpose" else "beginner"
                ),
                intended_outcome=outcome,
                problem="software_performance" if outcome == "repair" else None,
            )["tutorials"]
            for outcome in ("repair", "repurpose", "component reuse", "recycling")
        }

        self.assertEqual(mobile["repair"][0]["pathway_type"], "repair")
        self.assertEqual(mobile["recycling"][0]["pathway_type"], "recycling")
        self.assertEqual(
            mobile["component reuse"][0]["id"],
            "MOB_COMPONENT_ASSESSMENT_01"
        )
        mobile_repurpose_ids = {
            item.get("id", item.get("tutorial_id"))
            for item in mobile["repurpose"]
        }
        self.assertIn("MOB_REPURPOSE_CAMERA_01", mobile_repurpose_ids)
        self.assertIn("MOB_REPURPOSE_MUSIC_01", mobile_repurpose_ids)
        self.assertEqual(laptop["repair"][0]["pathway_type"], "repair")
        self.assertEqual(laptop["recycling"][0]["pathway_type"], "recycling")
        self.assertEqual(
            {item["id"] for item in laptop["component reuse"]},
            {"LAP_REUSE_SSD_01", "LAP_COMPONENT_RAM_01"}
        )
        self.assertEqual(
            {
                item["id"]
                for item in recommend_tutorials(
                    "laptop",
                    intended_outcome="component recovery"
                )["tutorials"]
            },
            {"LAP_REUSE_SSD_01", "LAP_COMPONENT_RAM_01"}
        )
        self.assertTrue(
            any(item["id"] == "LAP_REPURPOSE_SERVER_01"
                for item in laptop["repurpose"])
        )

        for recommendations in (mobile, laptop):
            for pathway_tutorials in recommendations.values():
                self.assertTrue(pathway_tutorials)
                self.assertTrue(pathway_tutorials[0]["steps"])
                self.assertTrue(
                    pathway_tutorials[0].get("safety_requirements")
                    or pathway_tutorials[0].get("safety")
                )
                self.assertTrue(pathway_tutorials[0]["stop_conditions"])

    def test_repair_matching_is_device_and_problem_specific(self):
        mobile = recommend_tutorials(
            "mobile",
            intended_outcome="repair",
            problem="charging_issue",
        )
        laptop = recommend_tutorials(
            "laptop",
            intended_outcome="repair",
            problem="charging_issue",
        )

        self.assertEqual(len(mobile["tutorials"]), 1)
        self.assertEqual(
            mobile["tutorials"][0]["id"],
            "MOB_REPAIR_CHARGING_EXTERNAL_CHECK_01",
        )
        self.assertEqual(
            laptop["tutorials"][0]["id"],
            "LAP_REPAIR_CHARGING_EXTERNAL_CHECK_01",
        )
        self.assertNotEqual(
            mobile["tutorials"][0]["issue"],
            laptop["tutorials"][0]["issue"],
        )

        laptop_software = recommend_tutorials(
            "laptop",
            intended_outcome="repair",
            problem="software_troubleshooting",
        )
        self.assertEqual(
            laptop_software["tutorials"][0]["id"],
            "LAP_REPAIR_SOFTWARE_TROUBLESHOOTING_01",
        )

    def test_repair_knowledge_has_numbered_actionable_steps_and_verification(self):
        cases = (
            ("mobile", "software_performance"),
            ("mobile", "charging_issue"),
            ("laptop", "software_performance"),
            ("laptop", "software_troubleshooting"),
            ("laptop", "charging_issue"),
        )
        for device_type, problem in cases:
            with self.subTest(device_type=device_type, problem=problem):
                tutorial = recommend_tutorials(
                    device_type,
                    intended_outcome="repair",
                    problem=problem,
                )["tutorials"][0]
                steps = tutorial["steps"]
                self.assertTrue(tutorial["what_you_will_learn"])
                self.assertTrue(tutorial["required_skills"])
                self.assertTrue(tutorial["tools"])
                self.assertIn("materials", tutorial)
                self.assertTrue(tutorial["preparation_safety_checks"])
                self.assertTrue(tutorial["verification"])
                self.assertTrue(tutorial["if_problem_persists"])
                self.assertTrue(tutorial["professional_repair_necessary"])
                self.assertEqual(
                    [step["step_number"] for step in steps],
                    list(range(1, len(steps) + 1)),
                )
                self.assertTrue(
                    all(step["title"] and step["instructions"]
                        and step["completion_criteria"] for step in steps)
                )
                self.assertTrue(
                    all(
                        len(step["instructions"]) >= 50
                        and "fix the issue" not in step["instructions"].lower()
                        and "check the device" not in step["instructions"].lower()
                        for step in steps
                    )
                )

    def test_repair_guidance_includes_beginner_and_intermediate_classification(self):
        beginner = recommend_tutorials(
            "mobile",
            intended_outcome="repair",
            problem="software_performance",
        )["tutorials"][0]
        intermediate = recommend_tutorials(
            "mobile",
            intended_outcome="repair",
            problem="persistent_software_problem",
        )["tutorials"][0]

        self.assertEqual(beginner["safety_classification"], "beginner_friendly")
        self.assertEqual(intermediate["safety_classification"], "intermediate")
        self.assertTrue(beginner["required_skills"])
        self.assertTrue(intermediate["stop_conditions"])

        beginner_result = recommend_tutorials(
            "mobile",
            skill_level="beginner",
            intended_outcome="repair",
            problem="persistent_software_problem",
        )
        self.assertEqual(beginner_result["tutorials"], [])
        self.assertIn("requires: Intermediate", beginner_result["message"])

    def test_dangerous_problems_are_professional_only_without_repair_steps(self):
        cases = (
            ("mobile", "battery_swelling"),
            ("mobile", "water_damage"),
            ("laptop", "exposed_wiring"),
            ("laptop", "fan_overheating"),
        )

        for device_type, problem in cases:
            with self.subTest(device_type=device_type, problem=problem):
                result = recommend_tutorials(
                    device_type,
                    intended_outcome="repair",
                    problem=problem,
                )
                tutorial = result["tutorials"][0]
                self.assertEqual(
                    tutorial["safety_classification"],
                    "professional_only",
                )
                self.assertEqual(tutorial["steps"], [])
                self.assertIn("Professional-only", result["message"])

    def test_hazardous_symptom_overrides_a_beginner_repair_tutorial(self):
        cases = (
            (
                "mobile",
                "charging_issue",
                "The phone is unusually hot and smells burnt",
            ),
            (
                "laptop",
                "software_troubleshooting",
                "The power supply is crackling",
            ),
        )

        for device_type, problem, symptom in cases:
            with self.subTest(device_type=device_type, problem=problem):
                result = recommend_tutorials(
                    device_type,
                    intended_outcome="repair",
                    problem=problem,
                    symptom_description=symptom,
                )
                self.assertEqual(
                    result["tutorials"][0]["safety_classification"],
                    "professional_only",
                )
                self.assertEqual(result["tutorials"][0]["steps"], [])

    def test_unmatched_and_invalid_repair_problems_are_reported(self):
        result = recommend_tutorials(
            "mobile",
            intended_outcome="repair",
            problem="other",
        )

        self.assertEqual(result["tutorials"], [])
        self.assertIn(
            "No verified matching repair tutorial is currently available",
            result["message"],
        )
        with self.assertRaises(ValueError):
            recommend_tutorials(
                "mobile",
                intended_outcome="repair",
                problem="laptop_boot_failure",
            )

    def test_repair_without_problem_returns_device_specific_options(self):
        result = recommend_tutorials("laptop", intended_outcome="repair")

        self.assertEqual(result["tutorials"], [])
        self.assertIn(
            "boot_failure",
            [option["value"] for option in result["problem_options"]],
        )
        self.assertIn("Select a device problem", result["message"])


if __name__ == "__main__":
    unittest.main()
