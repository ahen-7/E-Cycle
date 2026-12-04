import os
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from uuid import uuid4

import main
from pydantic import ValidationError


class CommunityRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.original_db_path = main.DB_PATH
        self.original_admin_token = os.environ.get(
            "ECYCLE_COMMUNITY_ADMIN_TOKEN"
        )
        os.environ["ECYCLE_COMMUNITY_ADMIN_TOKEN"] = "test-community-admin"
        self.temporary_directory = tempfile.TemporaryDirectory()
        main.DB_PATH = Path(self.temporary_directory.name) / "community-test.db"
        main.create_database()
        self.participant_id = uuid4()

    def tearDown(self):
        main.DB_PATH = self.original_db_path
        if self.original_admin_token is None:
            os.environ.pop("ECYCLE_COMMUNITY_ADMIN_TOKEN", None)
        else:
            os.environ["ECYCLE_COMMUNITY_ADMIN_TOKEN"] = self.original_admin_token
        self.temporary_directory.cleanup()

    def propose_drive(self):
        start = date.today() + timedelta(days=14)
        result = main.propose_community_drive(
            main.CommunityDriveProposal(
                name="Neighbourhood e-waste collection",
                location="Community hall, North District",
                starts_on=start,
                ends_on=start + timedelta(days=1),
                accepted_categories=["mobile_phones", "batteries"],
                organiser_name="North District Group",
                organiser_type="Institution"
            )
        )
        return result["drive_id"]

    def test_drive_proposal_starts_proposed_and_is_not_demo_data(self):
        drive_id = self.propose_drive()

        result = main.get_community_drives(self.participant_id)
        drive = next(item for item in result["drives"] if item["id"] == drive_id)
        self.assertEqual(drive["status"], "Proposed")
        self.assertFalse(drive["is_demo"])
        self.assertEqual(drive["source_label"], "Community-submitted drive")
        self.assertFalse(drive["verification_recorded"])
        self.assertEqual(drive["accepted_categories"], ["mobile_phones", "batteries"])

    def test_interest_count_and_duplicate_registration(self):
        drive_id = self.propose_drive()
        request = main.CommunityDriveInterest(
            participant_id=self.participant_id
        )

        result = main.register_drive_interest(drive_id, request)
        self.assertEqual(result["participation_count"], 1)
        with self.assertRaises(main.HTTPException) as error:
            main.register_drive_interest(drive_id, request)
        self.assertEqual(error.exception.status_code, 409)

        drive = main.get_community_drives(self.participant_id)["drives"][0]
        self.assertTrue(drive["registered"])
        self.assertEqual(drive["participation_count"], 1)

    def test_completed_and_past_drives_do_not_accept_new_interest(self):
        drive_id = self.propose_drive()
        connection = main.get_connection()
        connection.execute(
            "UPDATE community_drives SET status = 'Completed' WHERE id = ?",
            (drive_id,)
        )
        connection.commit()
        connection.close()

        with self.assertRaises(main.HTTPException) as error:
            main.register_drive_interest(
                drive_id,
                main.CommunityDriveInterest(participant_id=self.participant_id)
            )
        self.assertEqual(error.exception.status_code, 409)

    def test_drive_status_requires_admin_evidence_and_valid_transitions(self):
        drive_id = self.propose_drive()
        verify_request = main.CommunityDriveStatusUpdate(
            status="Verified",
            admin_name="Community admin",
            evidence="Venue and collection arrangements checked."
        )
        with self.assertRaises(main.HTTPException) as error:
            main.update_community_drive_status(
                drive_id,
                verify_request,
                admin_token="wrong-token"
            )
        self.assertEqual(error.exception.status_code, 403)

        skip_verification = main.CommunityDriveStatusUpdate(
            status="Completed",
            admin_name="Community admin",
            evidence="Completion evidence recorded for review."
        )
        with self.assertRaises(main.HTTPException) as error:
            main.update_community_drive_status(
                drive_id,
                skip_verification,
                admin_token="test-community-admin"
            )
        self.assertEqual(error.exception.status_code, 409)

        verified = main.update_community_drive_status(
            drive_id,
            verify_request,
            admin_token="test-community-admin"
        )
        self.assertEqual(verified["status"], "Verified")
        self.assertTrue(verified["evidence_recorded"])

        with self.assertRaises(main.HTTPException) as error:
            main.update_community_drive_status(
                drive_id,
                skip_verification,
                admin_token="test-community-admin"
            )
        self.assertEqual(error.exception.status_code, 409)

        connection = main.get_connection()
        connection.execute(
            "UPDATE community_drives SET ends_on = ? WHERE id = ?",
            ((date.today() - timedelta(days=1)).isoformat(), drive_id)
        )
        connection.commit()
        connection.close()
        completed = main.update_community_drive_status(
            drive_id,
            skip_verification,
            admin_token="test-community-admin"
        )
        self.assertEqual(completed["status"], "Completed")
        self.assertTrue(completed["evidence_recorded"])

        connection = main.get_connection()
        evidence_rows = connection.execute(
            """
            SELECT from_status, to_status, evidence
            FROM community_drive_status_events
            WHERE drive_id = ? ORDER BY id
            """,
            (drive_id,)
        ).fetchall()
        connection.close()
        self.assertEqual(
            [(row["from_status"], row["to_status"]) for row in evidence_rows],
            [("Proposed", "Verified"), ("Verified", "Completed")]
        )
        self.assertTrue(all(row["evidence"] for row in evidence_rows))

    def test_contributions_separate_user_reports_from_verified_totals(self):
        contribution = main.CommunityContributionRequest(
            participant_id=self.participant_id,
            category="mobile_phones",
            quantity=2.5,
            unit="kg"
        )
        contribution_id = main.report_community_contribution(contribution)[
            "contribution_id"
        ]
        initial = main.get_community_contributions(self.participant_id)
        self.assertEqual(initial["summary"]["User-reported"]["kg"], 2.5)
        self.assertEqual(initial["summary"]["Verified"]["kg"], 0)
        self.assertEqual(initial["my_contributions"][0]["status"], "User-reported")

        verified = main.verify_community_contribution(
            contribution_id,
            main.CommunityContributionVerification(
                admin_name="Community admin",
                evidence="Scale record reviewed and matched to collection log."
            ),
            admin_token="test-community-admin"
        )
        self.assertEqual(verified["status"], "Verified")

        summary = main.get_community_contributions(self.participant_id)
        self.assertEqual(summary["summary"]["User-reported"]["kg"], 0)
        self.assertEqual(summary["summary"]["Verified"]["kg"], 2.5)
        self.assertEqual(summary["my_contributions"][0]["status"], "Verified")

    def test_item_quantity_accepts_whole_numbers_and_rejects_decimals(self):
        accepted = main.CommunityContributionRequest(
            participant_id=self.participant_id,
            category="mobile_phones",
            quantity=4,
            unit="items"
        )
        main.report_community_contribution(accepted)
        contribution_data = main.get_community_contributions(self.participant_id)

        self.assertEqual(contribution_data["summary"]["User-reported"]["items"], 4)
        self.assertIsInstance(
            contribution_data["summary"]["User-reported"]["items"],
            int
        )
        self.assertEqual(contribution_data["my_contributions"][0]["quantity"], 4)
        self.assertIsInstance(
            contribution_data["my_contributions"][0]["quantity"],
            int
        )

        fractional = main.CommunityContributionRequest(
            participant_id=self.participant_id,
            category="mobile_phones",
            quantity=4.01,
            unit="items"
        )
        with self.assertRaises(main.HTTPException) as error:
            main.report_community_contribution(fractional)
        self.assertEqual(error.exception.status_code, 400)
        self.assertIn("whole number", error.exception.detail)
        self.assertIn("4.01", error.exception.detail)

    def test_zero_and_negative_contributions_are_rejected(self):
        for quantity in (0, -1):
            with self.subTest(quantity=quantity):
                with self.assertRaises(ValidationError):
                    main.CommunityContributionRequest(
                        participant_id=self.participant_id,
                        category="mobile_phones",
                        quantity=quantity,
                        unit="items"
                    )

    def test_milestone_is_proposed_until_verified_with_recorded_evidence(self):
        result = main.propose_community_milestone(
            main.CommunityMilestoneProposal(
                participant_id=self.participant_id,
                title="Collected device weight",
                metric_name="Collected e-waste",
                metric_value=12.5,
                metric_unit="kg",
                evidence_note="Participant-reported collection weighing summary."
            )
        )
        milestone_id = result["milestone_id"]
        before = main.get_community_milestones()["milestones"][0]
        self.assertEqual(before["status"], "Proposed")
        self.assertFalse(before["verification_evidence_recorded"])

        main.verify_community_milestone(
            milestone_id,
            main.CommunityMilestoneVerification(
                admin_name="Community admin",
                evidence="Weighing record and collection receipt reviewed."
            ),
            admin_token="test-community-admin"
        )
        after = main.get_community_milestones()["milestones"][0]
        self.assertEqual(after["status"], "Verified")
        self.assertTrue(after["verification_evidence_recorded"])

    def test_admin_review_queue_requires_token_and_omits_participant_ids(self):
        drive_id = self.propose_drive()
        contribution_id = main.report_community_contribution(
            main.CommunityContributionRequest(
                participant_id=self.participant_id,
                drive_id=drive_id,
                category="batteries",
                quantity=2,
                unit="items"
            )
        )["contribution_id"]

        with self.assertRaises(main.HTTPException) as error:
            main.get_community_admin_review(admin_token="incorrect")
        self.assertEqual(error.exception.status_code, 403)

        review = main.get_community_admin_review(
            admin_token="test-community-admin"
        )
        self.assertEqual(review["proposed_drives"][0]["id"], drive_id)
        self.assertEqual(
            review["reported_contributions"][0]["id"],
            contribution_id
        )
        self.assertNotIn(
            "participant_id",
            review["reported_contributions"][0]
        )

    def test_knowledge_sharing_is_unverified_and_reports_hide_pending_review(self):
        result = main.create_community_knowledge_post(
            main.CommunityKnowledgePostRequest(
                participant_id=self.participant_id,
                category="Responsible recycling",
                title="Check collection requirements",
                content=(
                    "Confirm accepted item categories and handover instructions "
                    "with the local collection provider before travelling."
                )
            )
        )
        post_id = result["post_id"]
        post = main.get_community_knowledge()["posts"][0]
        self.assertEqual(post["trust_label"], "Community-shared / Unverified")
        self.assertNotIn("participant_id", post)

        report_request = main.CommunityKnowledgeReportRequest(
            reporter_id=uuid4(),
            reason="unsafe_advice"
        )
        main.report_community_knowledge(post_id, report_request)
        self.assertEqual(main.get_community_knowledge()["posts"], [])

        with self.assertRaises(main.HTTPException) as error:
            main.report_community_knowledge(post_id, report_request)
        self.assertEqual(error.exception.status_code, 409)

        main.moderate_community_knowledge(
            post_id,
            main.CommunityKnowledgeModeration(
                admin_name="Community admin",
                status="Published",
                note="Reviewed and cleared for community visibility."
            ),
            admin_token="test-community-admin"
        )
        self.assertEqual(len(main.get_community_knowledge()["posts"]), 1)


if __name__ == "__main__":
    unittest.main()
