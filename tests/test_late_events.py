def make_event(
    number,
    timestamp,
    verdict="AC",
):
    return {
        "event_id": f"l{number}",
        "user_id": "u1",
        "platform": "Codeforces",
        "contest_id": "c1",
        "problem_id": f"p{number}",
        "submission_time": timestamp,
        "verdict": verdict,
        "topic": "graphs",
    }


def test_late_event_is_ordered_by_submission_time(client):

    client.post(
        "/events",
        json=make_event(
            1,
            "2026-08-16T10:00:00Z",
        ),
    )

    client.post(
        "/events",
        json=make_event(
            2,
            "2026-08-16T10:10:00Z",
            "WA",
        ),
    )

    # Arrives late but belongs between e1 and e2.
    client.post(
        "/events",
        json=make_event(
            3,
            "2026-08-16T10:05:00Z",
        ),
    )

    state = client.get(
        "/users/u1/topics/graphs/state"
    ).json()

    assert state["submissions"] == 3
    assert state["skill_score"] == 66.67