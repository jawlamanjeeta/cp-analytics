from app.database import (
    get_connection,
    init_db,
)

from app.schemas import EventCreate
from app.services.ingestion import ingest_event
from app.services.reconstruction import get_user_state


def payload(
    number,
    timestamp,
    verdict,
):

    return EventCreate(
        event_id=f"e{number}",
        user_id="u1",
        platform="Codeforces",
        contest_id="c1",
        problem_id=f"p{number}",
        submission_time=timestamp,
        verdict=verdict,
        topic="graphs",
    )


def test_different_arrival_orders_have_same_state(
    client,
    monkeypatch,
    tmp_path,
):

    events = [
        payload(
            1,
            "2026-08-16T10:00:00Z",
            "AC",
        ),
        payload(
            2,
            "2026-08-16T10:10:00Z",
            "WA",
        ),
        payload(
            3,
            "2026-08-16T10:05:00Z",
            "AC",
        ),
    ]

    for event in events:

        client.post(
            "/events",
            json=event.model_dump(
                mode="json"
            ),
        )

    first = client.get(
        "/users/u1/topics/graphs/state"
    ).json()["skill_score"]

    monkeypatch.setenv(
        "CP_ANALYTICS_DB",
        str(tmp_path / "reverse.db"),
    )

    init_db()

    for event in reversed(events):
        ingest_event(event)

    with get_connection() as conn:

        second = get_user_state(
            conn,
            "u1",
            "graphs",
        )["skill_score"]

    assert first == second