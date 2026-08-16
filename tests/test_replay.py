def test_replay_is_idempotent(client):

    payload = {
        "event_id": "r1",
        "user_id": "u1",
        "platform": "Codeforces",
        "contest_id": "c1",
        "problem_id": "p1",
        "submission_time": "2026-08-16T10:00:00Z",
        "verdict": "AC",
        "topic": "graphs",
    }

    client.post(
        "/events",
        json=payload,
    )

    before = client.get(
        "/users/u1/topics/graphs/state"
    ).json()

    from app.services.replay import replay_event

    replay_event("r1")
    replay_event("r1")

    after = client.get(
        "/users/u1/topics/graphs/state"
    ).json()

    assert (
        before["skill_score"]
        == after["skill_score"]
    )

    assert (
        before["submissions"]
        == after["submissions"]
    )