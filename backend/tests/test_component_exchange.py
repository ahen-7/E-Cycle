import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main


class ComponentExchangeTests(unittest.TestCase):
    def setUp(self):
        self.original_db_path = main.DB_PATH
        self.temporary_directory = tempfile.TemporaryDirectory()
        main.DB_PATH = Path(self.temporary_directory.name) / "exchange-test.db"
        main.create_database()

    def tearDown(self):
        main.DB_PATH = self.original_db_path
        self.temporary_directory.cleanup()

    def create_listing(self, owner, location, specifications):
        return main.create_component_listing(
            main.ComponentListingRequest(
                component_name="Laptop SSD",
                source_device="Notebook model X",
                specifications=specifications,
                condition="Untested",
                image_urls=["https://example.com/ssd.jpg"],
                owner_name=owner,
                location=location
            )
        )["listing"]

    def test_search_prioritizes_area_and_reports_spec_match(self):
        local = self.create_listing(
            "Local user", "Northside", {"interface": "SATA", "capacity": "512 GB"}
        )
        community = self.create_listing(
            "Community user", "Southside", {"interface": "SATA", "capacity": "512 GB"}
        )

        result = main.search_component_listings(
            main.ComponentSearchRequest(
                location="North",
                prioritize_local=True,
                specifications={"interface": "SATA"}
            )
        )

        self.assertEqual(
            [item["id"] for item in result["listings"]],
            [local["id"], community["id"]]
        )
        self.assertEqual(
            result["listings"][0]["compatibility"]["status"],
            "potential_match"
        )
        self.assertEqual(
            result["listings"][0]["trust_label"],
            "User-listed / Untested"
        )
        self.assertIsNone(result["listings"][0]["inspection_record"])

    def test_request_decisions_and_lifecycle_transitions(self):
        listing = self.create_listing(
            "Owner", "Central", {"interface": "NVMe"}
        )
        exchange_request = main.create_component_exchange_request(
            listing["id"],
            main.ComponentExchangeRequestCreate(
                requester_name="Requester",
                message="I can collect this week."
            )
        )
        self.assertEqual(exchange_request["listing_status"], "Requested")

        accepted = main.decide_component_exchange_request(
            exchange_request["request"]["id"],
            main.ComponentExchangeDecision(
                decision="accept",
                actor_name="Owner"
            )
        )
        self.assertEqual(accepted["listing_status"], "Reserved")

        exchanged = main.update_component_listing_status(
            listing["id"],
            main.ComponentLifecycleUpdate(status="Exchanged", actor_name="Owner")
        )
        self.assertEqual(exchanged["status"], "Exchanged")

        reused = main.update_component_listing_status(
            listing["id"],
            main.ComponentLifecycleUpdate(status="Reused", actor_name="Owner")
        )
        self.assertEqual(reused["status"], "Reused")

    def test_decision_locks_listing_before_request_and_commits_all_updates(self):
        listing = self.create_listing("Owner", "Central", {"interface": "NVMe"})
        first_request = main.create_component_exchange_request(
            listing["id"],
            main.ComponentExchangeRequestCreate(requester_name="First requester")
        )
        second_request = main.create_component_exchange_request(
            listing["id"],
            main.ComponentExchangeRequestCreate(requester_name="Second requester")
        )

        underlying = main.get_connection()
        operations = []

        class TrackingConnection:
            is_postgres = False

            def execute(self, statement, parameters=()):
                if statement.lstrip().upper().startswith("UPDATE"):
                    operations.append(("update", statement))
                return underlying.execute(statement, parameters)

            def execute_for_update(self, statement, parameters=()):
                operations.append(("lock", statement))
                return underlying.execute_for_update(statement, parameters)

            def begin_write_transaction(self):
                operations.append(("begin", ""))
                underlying.begin_write_transaction()

            def commit(self):
                operations.append(("commit", ""))
                underlying.commit()

            def rollback(self):
                operations.append(("rollback", ""))
                underlying.rollback()

            def close(self):
                underlying.close()

        with patch.object(
            main,
            "get_connection",
            return_value=TrackingConnection()
        ):
            result = main.decide_component_exchange_request(
                first_request["request"]["id"],
                main.ComponentExchangeDecision(
                    decision="accept",
                    actor_name="Owner"
                )
            )

        lock_statements = [
            statement for kind, statement in operations if kind == "lock"
        ]
        self.assertIn("FROM component_listings", lock_statements[0])
        self.assertIn("FROM component_exchange_requests", lock_statements[1])
        last_lock_index = max(
            index for index, (kind, _) in enumerate(operations)
            if kind == "lock"
        )
        update_indices = [
            index for index, (kind, _) in enumerate(operations)
            if kind == "update"
        ]
        commit_index = next(
            index for index, (kind, _) in enumerate(operations)
            if kind == "commit"
        )
        self.assertEqual(len(update_indices), 3)
        self.assertTrue(all(last_lock_index < index < commit_index for index in update_indices))
        self.assertEqual(result["status"], "Accepted")
        self.assertEqual(result["listing_status"], "Reserved")

        requests = main.get_component_exchange_requests("Owner")["requests"]
        statuses = {row["id"]: row["status"] for row in requests}
        self.assertEqual(statuses[first_request["request"]["id"]], "Accepted")
        self.assertEqual(statuses[second_request["request"]["id"]], "Declined")

    def test_non_owner_cannot_accept_request(self):
        listing = self.create_listing("Owner", "Central", {"interface": "SATA"})
        exchange_request = main.create_component_exchange_request(
            listing["id"],
            main.ComponentExchangeRequestCreate(requester_name="Requester")
        )

        with self.assertRaises(main.HTTPException) as error:
            main.decide_component_exchange_request(
                exchange_request["request"]["id"],
                main.ComponentExchangeDecision(
                    decision="accept",
                    actor_name="Someone else"
                )
            )

        self.assertEqual(error.exception.status_code, 403)

    def test_declining_last_request_returns_listing_to_available(self):
        listing = self.create_listing("Owner", "Central", {"interface": "SATA"})
        exchange_request = main.create_component_exchange_request(
            listing["id"],
            main.ComponentExchangeRequestCreate(requester_name="Requester")
        )

        result = main.decide_component_exchange_request(
            exchange_request["request"]["id"],
            main.ComponentExchangeDecision(
                decision="decline",
                actor_name="Owner"
            )
        )

        self.assertEqual(result["status"], "Declined")
        self.assertEqual(result["listing_status"], "Available")


if __name__ == "__main__":
    unittest.main()
