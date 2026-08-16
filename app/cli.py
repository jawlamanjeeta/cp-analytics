import argparse

from app.database import get_connection, init_db
from app.services.reconstruction import get_user_state
from app.services.replay import replay_event


def main():

    init_db()

    parser = argparse.ArgumentParser(
        description="Competitive programming analytics CLI"
    )

    sub = parser.add_subparsers(
        dest="command",
        required=True,
    )

    state = sub.add_parser(
        "get_user_state"
    )

    state.add_argument(
        "--user-id",
        required=True,
    )

    state.add_argument(
        "--topic",
        required=True,
    )

    audit = sub.add_parser(
        "get_audit_log"
    )

    audit.add_argument(
        "--user-id",
        required=True,
    )

    audit.add_argument(
        "--topic",
        required=True,
    )

    replay = sub.add_parser(
        "replay"
    )

    replay.add_argument(
        "--event-id",
        required=True,
    )

    args = parser.parse_args()

    if args.command == "get_user_state":

        with get_connection() as conn:
            result = get_user_state(
                conn,
                args.user_id,
                args.topic,
            )

        print(f"User: {result['user_id']}")
        print(f"Topic: {result['topic']}")
        print(f"Skill Score: {result['skill_score']}")
        print(f"Drift Status: {result['drift_status']}")
        print(f"Submissions: {result['submissions']}")

    elif args.command == "get_audit_log":

        with get_connection() as conn:

            rows = conn.execute(
                """
                SELECT
                    timestamp,
                    event_id,
                    old_skill_score,
                    new_skill_score,
                    reason_for_change
                FROM audit_log
                WHERE user_id = ?
                AND topic = ?
                ORDER BY timestamp, audit_id
                """,
                (
                    args.user_id,
                    args.topic,
                ),
            ).fetchall()

        for row in rows:
            print(
                f"{row['timestamp']} | "
                f"{row['event_id']} | "
                f"{row['old_skill_score']} -> "
                f"{row['new_skill_score']} | "
                f"{row['reason_for_change']}"
            )

    elif args.command == "replay":

        try:

            result = replay_event(
                args.event_id
            )

            print(
                f"Replayed: {args.event_id}"
            )

            print(
                f"Skill Score: {result['skill_score']}"
            )

            print(
                f"Drift Status: {result['drift_status']}"
            )

        except ValueError as exc:
            parser.error(str(exc))


if __name__ == "__main__":
    main()