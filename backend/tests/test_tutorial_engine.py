import unittest

from recovery_engine.knowledge_loader import load_knowledge_base
from recovery_engine.tutorial_engine import get_tutorials, recommend_tutorials


class TutorialEngineTests(unittest.TestCase):
    def test_mobile_tutorials_are_loaded_and_preserved(self):
        original = load_knowledge_base()["mobile_tutorials"]["tutorials"]

        self.assertEqual(get_tutorials("mobile"), original)
        result = recommend_tutorials(
            "mobile", skill_level="beginner", intended_outcome="repurpose"
        )
        self.assertEqual(result["tutorials"], original)
        self.assertEqual(result["tutorials"][0]["steps"], original[0]["steps"])
        self.assertEqual(
            result["tutorials"][0]["safety_requirements"],
            original[0]["safety_requirements"],
        )
        self.assertEqual(
            result["tutorials"][0]["stop_conditions"],
            original[0]["stop_conditions"],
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

    def test_no_outcome_match_returns_message(self):
        result = recommend_tutorials("mobile", intended_outcome="recycling")

        self.assertEqual(result["tutorials"], [])
        self.assertIn("No mobile tutorials matched", result["message"])


if __name__ == "__main__":
    unittest.main()
