def event(
    event_id="e1",
    verdict="AC",
    t="2026-08-16T10:00:00Z",
):
    return {
        "event_id": event_id,
        "user_id": "u1",
        "platform": "Codeforces",
        "contest_id": "c1",
        "problem_id": event_id,
        "submission_time": t,
        "verdict": verdict,
        "topic": "graphs",
    }


def test_ingestion_accepts_valid_event(client):

    response = client.post(
        "/events",
        json=event(),
    )

    assert response.status_code == 200
    assert response.json()["status"] == "accepted"