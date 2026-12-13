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

    def test_unknown_outcome_returns_message(self):
        result = recommend_tutorials("mobile", intended_outcome="unsupported")

        self.assertEqual(result["tutorials"], [])
        self.assertIn("No mobile tutorials matched", result["message"])

    def test_all_four_pathways_return_device_guidance_and_preserve_existing(self):
        mobile = {
            outcome: recommend_tutorials(
                "mobile",
                skill_level="beginner",
                intended_outcome=outcome
            )["tutorials"]
            for outcome in ("repair", "repurpose", "component reuse", "recycling")
        }
        laptop = {
            outcome: recommend_tutorials(
                "laptop",
                skill_level="beginner",
                intended_outcome=outcome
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


if __name__ == "__main__":
    unittest.main()
