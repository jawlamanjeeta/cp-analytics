from datetime import datetime, timezone


def add_audit(
    conn,
    event_id: str,
    user_id: str,
    topic: str,
    timestamp: str,
    old_score: float,
    new_score: float,
    reason: str,
) -> None:

    conn.execute(
        """
        INSERT OR IGNORE INTO audit_log
        (
            event_id,
            user_id,
            topic,
            timestamp,
            old_skill_score,
            new_skill_score,
            reason_for_change,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            event_id,
            user_id,
            topic,
            timestamp,
            old_score,
            new_score,
            reason,
            datetime.now(timezone.utc).isoformat(),
        ),
    )