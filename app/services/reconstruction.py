import sqlite3

from app.models import Event
from app.services.audit import add_audit
from app.services.conflict import canonicalize
from app.services.drift import detect_drift
from app.services.scoring import build_score_history


def rebuild_user_topic(
    conn: sqlite3.Connection,
    user_id: str,
    topic: str,
) -> dict:

    rows = conn.execute(
        """
        SELECT *
        FROM events
        WHERE user_id = ?
        AND topic = ?
        """,
        (user_id, topic),
    ).fetchall()

    events = canonicalize(
        [Event.from_row(row) for row in rows]
    )

    old_rows = conn.execute(
        """
        SELECT event_id, timestamp, skill_score
        FROM skill_state
        WHERE user_id = ?
        AND topic = ?
        """,
        (user_id, topic),
    ).fetchall()

    old_scores = {
        row["event_id"]: float(row["skill_score"])
        for row in old_rows
    }

    conn.execute(
        """
        DELETE FROM skill_state
        WHERE user_id = ?
        AND topic = ?
        """,
        (user_id, topic),
    )

    scores = build_score_history(events)

    latest_status = "STABLE"
    latest_reason = "No submissions"

    for index, (event, score) in enumerate(
        zip(events, scores),
        start=1,
    ):

        status, reason = detect_drift(
            scores[:index],
            events[:index],
        )

        latest_status = status
        latest_reason = reason

        old_score = old_scores.get(
            event.event_id,
            0.0 if index == 1 else scores[index - 2],
        )

        conn.execute(
            """
            INSERT INTO skill_state
            (
                user_id,
                topic,
                version,
                timestamp,
                event_id,
                skill_score,
                drift_status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                topic,
                index,
                event.submission_time,
                event.event_id,
                score,
                status,
            ),
        )

        if (
            event.event_id not in old_scores
            or abs(old_score - score) > 1e-9
        ):
            add_audit(
                conn,
                event.event_id,
                user_id,
                topic,
                event.submission_time,
                old_score,
                score,
                f"verdict={event.verdict}; {reason}",
            )

    return {
        "user_id": user_id,
        "topic": topic,
        "skill_score": scores[-1] if scores else 0.0,
        "drift_status": latest_status,
        "drift_reason": latest_reason,
        "submissions": len(events),
    }


def get_user_state(
    conn: sqlite3.Connection,
    user_id: str,
    topic: str,
) -> dict:

    row = conn.execute(
        """
        SELECT
            user_id,
            topic,
            skill_score,
            drift_status
        FROM skill_state
        WHERE user_id = ?
        AND topic = ?
        ORDER BY version DESC
        LIMIT 1
        """,
        (user_id, topic),
    ).fetchone()

    count = conn.execute(
        """
        SELECT COUNT(*) AS count
        FROM skill_state
        WHERE user_id = ?
        AND topic = ?
        """,
        (user_id, topic),
    ).fetchone()["count"]

    if row is None:
        return {
            "user_id": user_id,
            "topic": topic,
            "skill_score": 0.0,
            "drift_status": "STABLE",
            "submissions": 0,
        }

    return {
        **dict(row),
        "submissions": count,
    }