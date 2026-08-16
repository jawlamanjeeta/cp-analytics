from collections import defaultdict

from app.models import Event


VERDICT_PRIORITY = {
    "WA": 1,
    "TLE": 1,
    "AC": 2,
}


def submission_key(event: Event):
    return (
        event.user_id,
        event.platform,
        event.contest_id,
        event.problem_id,
        event.submission_time,
    )


def canonicalize(events: list[Event]) -> list[Event]:
    groups = defaultdict(list)

    for event in events:
        groups[submission_key(event)].append(event)

    winners = []

    for group in groups.values():
        winner = max(
            group,
            key=lambda event: (
                VERDICT_PRIORITY[event.verdict],
                event.event_id,
            ),
        )

        winners.append(winner)

    return sorted(
        winners,
        key=lambda event: (
            event.submission_time,
            event.platform,
            event.contest_id,
            event.problem_id,
            event.event_id,
        ),
    )