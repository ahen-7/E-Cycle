import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from database import (
    DatabaseConnection,
    _POSTGRES_SCHEMA,
    _translate_qmark_placeholders,
    connect,
    current_timestamp_expression,
    is_postgres_configured,
    insert_returning_id,
)


class _FakeCursor:
    def fetchone(self):
        return {"id": 41}


class _FakePostgresConnection:
    def __init__(self):
        self.statements = []

    def execute(self, statement, parameters=()):
        self.statements.append((statement, parameters))
        return _FakeCursor()


class DatabaseAdapterTests(unittest.TestCase):
    def test_placeholder_translation_skips_quoted_text_and_comments(self):
        statement = (
            "SELECT '?' AS literal, ? AS value, \"?\" AS name -- ?\n"
            "WHERE text = 'it''s ?' AND count = ? /* ? */"
        )
        self.assertEqual(
            _translate_qmark_placeholders(statement),
            (
                "SELECT '?' AS literal, %s AS value, \"?\" AS name -- ?\n"
                "WHERE text = 'it''s ?' AND count = %s /* ? */"
            )
        )

    def test_postgres_connection_uses_placeholders_row_locks_and_returning(self):
        raw_connection = _FakePostgresConnection()
        connection = DatabaseConnection(
            raw_connection,
            is_postgres=True,
            integrity_error_type=RuntimeError
        )
        connection.begin_write_transaction()
        connection.execute_for_update(
            "SELECT id FROM listings WHERE name = ?",
            ("local",)
        )
        inserted_id = insert_returning_id(
            connection,
            "INSERT INTO listings (name) VALUES (?)",
            ("part",)
        )

        self.assertEqual(
            raw_connection.statements,
            [
                ("SELECT id FROM listings WHERE name = %s FOR UPDATE", ("local",)),
                (
                    "INSERT INTO listings (name) VALUES (%s) RETURNING id",
                    ("part",)
                )
            ]
        )
        self.assertEqual(inserted_id, 41)

    def test_postgres_url_selects_postgres_backend(self):
        with patch.dict(
            os.environ,
            {"ECYCLE_DATABASE_URL": "postgresql://localhost/ecocycle"}
        ):
            self.assertTrue(is_postgres_configured())

    def test_timestamp_expressions_match_sqlite_api_format(self):
        sqlite_connection = DatabaseConnection(None, False, RuntimeError)
        postgres_connection = DatabaseConnection(None, True, RuntimeError)
        postgres_expression = (
            "to_char(CURRENT_TIMESTAMP AT TIME ZONE 'UTC', "
            "'YYYY-MM-DD HH24:MI:SS')"
        )

        self.assertEqual(
            current_timestamp_expression(sqlite_connection),
            "CURRENT_TIMESTAMP"
        )
        self.assertEqual(
            current_timestamp_expression(postgres_connection),
            postgres_expression
        )
        postgres_timestamp_defaults = [
            statement for statement in _POSTGRES_SCHEMA
            if "created_at TEXT NOT NULL DEFAULT" in statement
        ]
        self.assertEqual(len(postgres_timestamp_defaults), 9)
        self.assertTrue(all(
            postgres_expression in statement
            for statement in postgres_timestamp_defaults
        ))

    def test_sqlite_fallback_maps_rows_and_returns_generated_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "adapter-test.db"
            with patch.dict(os.environ, {"ECYCLE_DATABASE_URL": ""}):
                connection = connect(sqlite_path=path)
                try:
                    connection.execute(
                        "CREATE TABLE adapter_test "
                        "(id INTEGER PRIMARY KEY AUTOINCREMENT, value TEXT)"
                    )
                    inserted_id = insert_returning_id(
                        connection,
                        "INSERT INTO adapter_test (value) VALUES (?)",
                        ("works",)
                    )
                    connection.commit()
                    row = connection.execute(
                        "SELECT id, value FROM adapter_test WHERE id = ?",
                        (inserted_id,)
                    ).fetchone()
                    self.assertFalse(connection.is_postgres)
                    self.assertEqual(row["id"], inserted_id)
                    self.assertEqual(row["value"], "works")
                finally:
                    connection.close()


if __name__ == "__main__":
    unittest.main()
