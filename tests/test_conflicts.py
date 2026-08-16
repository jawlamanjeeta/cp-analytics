def test_ac_wins_same_submission(client):

    base = {
        "user_id": "u1",
        "platform": "Codeforces",
        "contest_id": "c1",
        "problem_id": "p1",
        "submission_time": "2026-08-16T10:00:00Z",
        "topic": "graphs",
    }

    response1 = client.post(
        "/events",
        json={
            **base,
            "event_id": "wa",
            "verdict": "WA",
        },
    )

    response2 = client.post(
        "/events",
        json={
            **base,
            "event_id": "ac",
            "verdict": "AC",
        },
    )

    assert response1.status_code == 200
    assert response2.status_code == 200

    state = client.get(
        "/users/u1/topics/graphs/state"
    ).json()

    assert state["submissions"] == 1
    assert state["skill_score"] == 100.0