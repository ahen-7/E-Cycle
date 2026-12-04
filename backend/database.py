"""Small SQLite/PostgreSQL connection adapter for the E-CYCLE API."""

import os
import sqlite3
from pathlib import Path


_DEFAULT_DB_PATH = Path(__file__).resolve().parent / "e_cycle.db"


class DatabaseIntegrityError(Exception):
    """Database constraint violation with a backend-independent type."""


class DatabaseConnection:
    def __init__(self, raw_connection, is_postgres, integrity_error_type):
        self._raw_connection = raw_connection
        self.is_postgres = is_postgres
        self._integrity_error_type = integrity_error_type

    def execute(self, statement, parameters=()):
        if self.is_postgres:
            statement = _translate_qmark_placeholders(statement)
        try:
            return self._raw_connection.execute(statement, parameters)
        except self._integrity_error_type as error:
            raise DatabaseIntegrityError(str(error)) from error

    def execute_for_update(self, statement, parameters=()):
        if self.is_postgres:
            statement = statement.rstrip().rstrip(";") + " FOR UPDATE"
        return self.execute(statement, parameters)

    def begin_write_transaction(self):
        if not self.is_postgres:
            self.execute("BEGIN IMMEDIATE")
        # Psycopg starts a transaction on the first statement and keeps it open.

    def commit(self):
        self._raw_connection.commit()

    def rollback(self):
        self._raw_connection.rollback()

    def close(self):
        self._raw_connection.close()


def _database_configuration():
    database_url = os.getenv("ECYCLE_DATABASE_URL", "").strip()
    if not database_url:
        return "sqlite", None

    if database_url.startswith("postgres://"):
        database_url = "postgresql://" + database_url[len("postgres://"):]
    elif database_url.startswith("postgresql+psycopg://"):
        database_url = "postgresql://" + database_url[len("postgresql+psycopg://"):]
    elif not database_url.startswith("postgresql://"):
        raise ValueError(
            "ECYCLE_DATABASE_URL must be a PostgreSQL connection URL."
        )

    return "postgres", database_url


def is_postgres_configured():
    return _database_configuration()[0] == "postgres"


def connect(sqlite_path=None):
    backend, database_url = _database_configuration()
    if backend == "postgres":
        try:
            import psycopg
            from psycopg.rows import dict_row
        except ImportError as error:
            raise RuntimeError(
                "Psycopg 3 is required when ECYCLE_DATABASE_URL is set."
            ) from error

        raw_connection = psycopg.connect(
            database_url,
            row_factory=dict_row
        )
        return DatabaseConnection(
            raw_connection,
            is_postgres=True,
            integrity_error_type=psycopg.IntegrityError
        )

    path = Path(sqlite_path) if sqlite_path is not None else _DEFAULT_DB_PATH
    path = path.expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    raw_connection = sqlite3.connect(path)
    raw_connection.execute("PRAGMA foreign_keys = ON")
    raw_connection.row_factory = sqlite3.Row
    return DatabaseConnection(
        raw_connection,
        is_postgres=False,
        integrity_error_type=sqlite3.IntegrityError
    )


def insert_returning_id(connection, statement, parameters=()):
    if not connection.is_postgres:
        return connection.execute(statement, parameters).lastrowid

    statement = statement.rstrip().rstrip(";") + " RETURNING id"
    row = connection.execute(statement, parameters).fetchone()
    if row is None:
        raise RuntimeError("The database did not return the generated ID.")
    return row["id"]


def current_timestamp_expression(connection):
    if connection.is_postgres:
        return "to_char(CURRENT_TIMESTAMP AT TIME ZONE 'UTC', 'YYYY-MM-DD HH24:MI:SS')"
    return "CURRENT_TIMESTAMP"


def _translate_qmark_placeholders(statement):
    """Translate unquoted qmark placeholders to Psycopg's %s syntax."""
    output = []
    index = 0
    state = "normal"

    while index < len(statement):
        char = statement[index]
        next_char = statement[index + 1] if index + 1 < len(statement) else ""

        if state == "single":
            output.append(char)
            if char == "'" and next_char == "'":
                output.append(next_char)
                index += 2
                continue
            if char == "'":
                state = "normal"
        elif state == "double":
            output.append(char)
            if char == '"' and next_char == '"':
                output.append(next_char)
                index += 2
                continue
            if char == '"':
                state = "normal"
        elif state == "line_comment":
            output.append(char)
            if char in "\r\n":
                state = "normal"
        elif state == "block_comment":
            output.append(char)
            if char == "*" and next_char == "/":
                output.append(next_char)
                index += 2
                state = "normal"
                continue
        else:
            if char == "'":
                state = "single"
                output.append(char)
            elif char == '"':
                state = "double"
                output.append(char)
            elif char == "-" and next_char == "-":
                state = "line_comment"
                output.extend((char, next_char))
                index += 2
                continue
            elif char == "/" and next_char == "*":
                state = "block_comment"
                output.extend((char, next_char))
                index += 2
                continue
            elif char == "?":
                output.append("%s")
            else:
                output.append(char)

        index += 1

    return "".join(output)


_SQLITE_SCHEMA = (
    """
    CREATE TABLE IF NOT EXISTS devices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        device_type TEXT NOT NULL,
        brand TEXT NOT NULL,
        model TEXT NOT NULL,
        age_years REAL NOT NULL,
        condition TEXT NOT NULL,
        status TEXT NOT NULL,
        notes TEXT
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS component_listings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        component_name TEXT NOT NULL,
        source_device TEXT NOT NULL,
        specifications TEXT NOT NULL,
        condition TEXT NOT NULL,
        image_urls TEXT NOT NULL,
        owner_name TEXT NOT NULL,
        location TEXT NOT NULL,
        hazardous INTEGER NOT NULL DEFAULT 0,
        status TEXT NOT NULL DEFAULT 'Available'
            CHECK (status IN ('Available', 'Requested', 'Reserved', 'Exchanged', 'Reused')),
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS component_exchange_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        listing_id INTEGER NOT NULL,
        requester_name TEXT NOT NULL,
        message TEXT NOT NULL DEFAULT '',
        status TEXT NOT NULL DEFAULT 'Pending'
            CHECK (status IN ('Pending', 'Accepted', 'Declined')),
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (listing_id) REFERENCES component_listings(id) ON DELETE CASCADE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS community_drives (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        location TEXT NOT NULL,
        starts_on TEXT NOT NULL,
        ends_on TEXT NOT NULL,
        accepted_categories TEXT NOT NULL,
        organiser_name TEXT NOT NULL,
        organiser_type TEXT NOT NULL
            CHECK (organiser_type IN ('Individual', 'Institution')),
        status TEXT NOT NULL DEFAULT 'Proposed'
            CHECK (status IN ('Proposed', 'Verified', 'Completed')),
        is_demo INTEGER NOT NULL DEFAULT 0 CHECK (is_demo IN (0, 1)),
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS community_drive_interests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        drive_id INTEGER NOT NULL,
        participant_id TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        UNIQUE (drive_id, participant_id),
        FOREIGN KEY (drive_id) REFERENCES community_drives(id) ON DELETE CASCADE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS community_drive_status_events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        drive_id INTEGER NOT NULL,
        from_status TEXT NOT NULL,
        to_status TEXT NOT NULL
            CHECK (to_status IN ('Verified', 'Completed')),
        changed_by TEXT NOT NULL,
        evidence TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (drive_id) REFERENCES community_drives(id) ON DELETE CASCADE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS community_contributions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        participant_id TEXT NOT NULL,
        drive_id INTEGER,
        category TEXT NOT NULL,
        quantity REAL NOT NULL CHECK (quantity > 0),
        unit TEXT NOT NULL CHECK (unit IN ('items', 'kg')),
        status TEXT NOT NULL DEFAULT 'User-reported'
            CHECK (status IN ('User-reported', 'Verified')),
        verification_evidence TEXT,
        verified_by TEXT,
        verified_at TEXT,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (drive_id) REFERENCES community_drives(id) ON DELETE SET NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS community_milestones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        metric_name TEXT NOT NULL,
        metric_value REAL NOT NULL CHECK (metric_value > 0),
        metric_unit TEXT NOT NULL,
        evidence_note TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Proposed'
            CHECK (status IN ('Proposed', 'Verified')),
        proposed_by TEXT NOT NULL,
        verification_evidence TEXT,
        verified_by TEXT,
        verified_at TEXT,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS community_knowledge_posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        participant_id TEXT NOT NULL,
        category TEXT NOT NULL
            CHECK (category IN (
                'Repair', 'Reuse', 'Component recovery',
                'Responsible recycling'
            )),
        title TEXT NOT NULL,
        content TEXT NOT NULL,
        moderation_status TEXT NOT NULL DEFAULT 'Published'
            CHECK (moderation_status IN ('Published', 'Reported', 'Hidden')),
        moderated_by TEXT,
        moderation_note TEXT,
        moderated_at TEXT,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS community_knowledge_reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        post_id INTEGER NOT NULL,
        reporter_id TEXT NOT NULL,
        reason TEXT NOT NULL
            CHECK (reason IN (
                'unsafe_advice', 'personal_information', 'spam_or_abuse', 'other'
            )),
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        UNIQUE (post_id, reporter_id),
        FOREIGN KEY (post_id) REFERENCES community_knowledge_posts(id)
            ON DELETE CASCADE
    )
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_component_listings_status_location
    ON component_listings(status, location)
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_component_requests_listing_status
    ON component_exchange_requests(listing_id, status)
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_community_drives_schedule
    ON community_drives(starts_on, ends_on, status)
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_community_contributions_status_unit
    ON community_contributions(status, unit)
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_community_knowledge_status
    ON community_knowledge_posts(moderation_status, created_at)
    """
)


_POSTGRES_SCHEMA = (
    """
    CREATE TABLE IF NOT EXISTS devices (
        id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
        device_type TEXT NOT NULL,
        brand TEXT NOT NULL,
        model TEXT NOT NULL,
        age_years DOUBLE PRECISION NOT NULL,
        condition TEXT NOT NULL,
        status TEXT NOT NULL,
        notes TEXT
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS component_listings (
        id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
        component_name TEXT NOT NULL,
        source_device TEXT NOT NULL,
        specifications TEXT NOT NULL,
        condition TEXT NOT NULL,
        image_urls TEXT NOT NULL,
        owner_name TEXT NOT NULL,
        location TEXT NOT NULL,
        hazardous INTEGER NOT NULL DEFAULT 0,
        status TEXT NOT NULL DEFAULT 'Available'
            CHECK (status IN ('Available', 'Requested', 'Reserved', 'Exchanged', 'Reused')),
        created_at TEXT NOT NULL DEFAULT to_char(CURRENT_TIMESTAMP AT TIME ZONE 'UTC', 'YYYY-MM-DD HH24:MI:SS')
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS component_exchange_requests (
        id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
        listing_id BIGINT NOT NULL,
        requester_name TEXT NOT NULL,
        message TEXT NOT NULL DEFAULT '',
        status TEXT NOT NULL DEFAULT 'Pending'
            CHECK (status IN ('Pending', 'Accepted', 'Declined')),
        created_at TEXT NOT NULL DEFAULT to_char(CURRENT_TIMESTAMP AT TIME ZONE 'UTC', 'YYYY-MM-DD HH24:MI:SS'),
        FOREIGN KEY (listing_id) REFERENCES component_listings(id) ON DELETE CASCADE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS community_drives (
        id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
        name TEXT NOT NULL,
        location TEXT NOT NULL,
        starts_on TEXT NOT NULL,
        ends_on TEXT NOT NULL,
        accepted_categories TEXT NOT NULL,
        organiser_name TEXT NOT NULL,
        organiser_type TEXT NOT NULL
            CHECK (organiser_type IN ('Individual', 'Institution')),
        status TEXT NOT NULL DEFAULT 'Proposed'
            CHECK (status IN ('Proposed', 'Verified', 'Completed')),
        is_demo INTEGER NOT NULL DEFAULT 0 CHECK (is_demo IN (0, 1)),
        created_at TEXT NOT NULL DEFAULT to_char(CURRENT_TIMESTAMP AT TIME ZONE 'UTC', 'YYYY-MM-DD HH24:MI:SS')
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS community_drive_interests (
        id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
        drive_id BIGINT NOT NULL,
        participant_id TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT to_char(CURRENT_TIMESTAMP AT TIME ZONE 'UTC', 'YYYY-MM-DD HH24:MI:SS'),
        UNIQUE (drive_id, participant_id),
        FOREIGN KEY (drive_id) REFERENCES community_drives(id) ON DELETE CASCADE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS community_drive_status_events (
        id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
        drive_id BIGINT NOT NULL,
        from_status TEXT NOT NULL,
        to_status TEXT NOT NULL
            CHECK (to_status IN ('Verified', 'Completed')),
        changed_by TEXT NOT NULL,
        evidence TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT to_char(CURRENT_TIMESTAMP AT TIME ZONE 'UTC', 'YYYY-MM-DD HH24:MI:SS'),
        FOREIGN KEY (drive_id) REFERENCES community_drives(id) ON DELETE CASCADE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS community_contributions (
        id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
        participant_id TEXT NOT NULL,
        drive_id BIGINT,
        category TEXT NOT NULL,
        quantity DOUBLE PRECISION NOT NULL CHECK (quantity > 0),
        unit TEXT NOT NULL CHECK (unit IN ('items', 'kg')),
        status TEXT NOT NULL DEFAULT 'User-reported'
            CHECK (status IN ('User-reported', 'Verified')),
        verification_evidence TEXT,
        verified_by TEXT,
        verified_at TEXT,
        created_at TEXT NOT NULL DEFAULT to_char(CURRENT_TIMESTAMP AT TIME ZONE 'UTC', 'YYYY-MM-DD HH24:MI:SS'),
        FOREIGN KEY (drive_id) REFERENCES community_drives(id) ON DELETE SET NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS community_milestones (
        id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
        title TEXT NOT NULL,
        metric_name TEXT NOT NULL,
        metric_value DOUBLE PRECISION NOT NULL CHECK (metric_value > 0),
        metric_unit TEXT NOT NULL,
        evidence_note TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Proposed'
            CHECK (status IN ('Proposed', 'Verified')),
        proposed_by TEXT NOT NULL,
        verification_evidence TEXT,
        verified_by TEXT,
        verified_at TEXT,
        created_at TEXT NOT NULL DEFAULT to_char(CURRENT_TIMESTAMP AT TIME ZONE 'UTC', 'YYYY-MM-DD HH24:MI:SS')
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS community_knowledge_posts (
        id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
        participant_id TEXT NOT NULL,
        category TEXT NOT NULL
            CHECK (category IN (
                'Repair', 'Reuse', 'Component recovery',
                'Responsible recycling'
            )),
        title TEXT NOT NULL,
        content TEXT NOT NULL,
        moderation_status TEXT NOT NULL DEFAULT 'Published'
            CHECK (moderation_status IN ('Published', 'Reported', 'Hidden')),
        moderated_by TEXT,
        moderation_note TEXT,
        moderated_at TEXT,
        created_at TEXT NOT NULL DEFAULT to_char(CURRENT_TIMESTAMP AT TIME ZONE 'UTC', 'YYYY-MM-DD HH24:MI:SS')
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS community_knowledge_reports (
        id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
        post_id BIGINT NOT NULL,
        reporter_id TEXT NOT NULL,
        reason TEXT NOT NULL
            CHECK (reason IN (
                'unsafe_advice', 'personal_information', 'spam_or_abuse', 'other'
            )),
        created_at TEXT NOT NULL DEFAULT to_char(CURRENT_TIMESTAMP AT TIME ZONE 'UTC', 'YYYY-MM-DD HH24:MI:SS'),
        UNIQUE (post_id, reporter_id),
        FOREIGN KEY (post_id) REFERENCES community_knowledge_posts(id)
            ON DELETE CASCADE
    )
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_component_listings_status_location
    ON component_listings(status, location)
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_component_requests_listing_status
    ON component_exchange_requests(listing_id, status)
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_community_drives_schedule
    ON community_drives(starts_on, ends_on, status)
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_community_contributions_status_unit
    ON community_contributions(status, unit)
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_community_knowledge_status
    ON community_knowledge_posts(moderation_status, created_at)
    """
)


def create_database(sqlite_path=None):
    connection = connect(sqlite_path=sqlite_path)
    schema = _POSTGRES_SCHEMA if connection.is_postgres else _SQLITE_SCHEMA
    try:
        for statement in schema:
            connection.execute(statement)
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
