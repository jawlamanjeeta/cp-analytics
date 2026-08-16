import os
import sqlite3
from pathlib import Path


DEFAULT_DB = Path(__file__).resolve().parent.parent / "data" / "analytics.db"


def db_path() -> Path:
    return Path(os.getenv("CP_ANALYTICS_DB", str(DEFAULT_DB)))


def get_connection() -> sqlite3.Connection:
    path = db_path()
    path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS events (
                event_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                platform TEXT NOT NULL,
                contest_id TEXT NOT NULL,
                problem_id TEXT NOT NULL,
                submission_time TEXT NOT NULL,
                verdict TEXT NOT NULL CHECK(verdict IN ('AC', 'WA', 'TLE')),
                topic TEXT NOT NULL,
                received_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_events_user_topic
            ON events(user_id, topic, submission_time);

            CREATE TABLE IF NOT EXISTS skill_state (
                user_id TEXT NOT NULL,
                topic TEXT NOT NULL,
                version INTEGER NOT NULL,
                timestamp TEXT NOT NULL,
                event_id TEXT NOT NULL,
                skill_score REAL NOT NULL,
                drift_status TEXT NOT NULL,
                PRIMARY KEY(user_id, topic, version)
            );

            CREATE TABLE IF NOT EXISTS audit_log (
                audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id TEXT NOT NULL,
                user_id TEXT NOT NULL,
                topic TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                old_skill_score REAL NOT NULL,
                new_skill_score REAL NOT NULL,
                reason_for_change TEXT NOT NULL,
                created_at TEXT NOT NULL,
                UNIQUE(
                    event_id,
                    timestamp,
                    new_skill_score,
                    reason_for_change
                )
            );

            CREATE INDEX IF NOT EXISTS idx_audit_user_topic
            ON audit_log(user_id, topic, timestamp);
            """
        )