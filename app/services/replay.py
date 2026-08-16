from app.database import get_connection
from app.services.reconstruction import rebuild_user_topic


def replay_event(event_id: str) -> dict:

    with get_connection() as conn:

        row = conn.execute(
            """
            SELECT user_id, topic
            FROM events
            WHERE event_id = ?
            """,
            (event_id,),
        ).fetchone()

        if row is None:
            raise ValueError(
                f"Event not found: {event_id}"
            )

        result = rebuild_user_topic(
            conn,
            row["user_id"],
            row["topic"],
        )

        conn.commit()

        return result