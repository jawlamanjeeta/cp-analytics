import sqlite3
from datetime import datetime, timezone

from app.database import get_connection
from app.schemas import EventCreate
from app.services.reconstruction import rebuild_user_topic


class DuplicateEventError(Exception):
    pass


def ingest_event(event: EventCreate) -> None:

    conn = get_connection()

    try:
        timestamp = (
            event.submission_time
            .astimezone(timezone.utc)
            .isoformat()
        )

        received_at = datetime.now(
            timezone.utc
        ).isoformat()

        try:
            conn.execute(
                """
                INSERT INTO events
                (
                    event_id,
                    user_id,
                    platform,
                    contest_id,
                    problem_id,
                    submission_time,
                    verdict,
                    topic,
                    received_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event.event_id,
                    event.user_id,
                    event.platform,
                    event.contest_id,
                    event.problem_id,
                    timestamp,
                    event.verdict,
                    event.topic,
                    received_at,
                ),
            )

        except sqlite3.IntegrityError as exc:

            if "event_id" in str(exc):
                raise DuplicateEventError(
                    event.event_id
                ) from exc

            raise

        rebuild_user_topic(
            conn,
            event.user_id,
            event.topic,
        )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()