def make_event(number, verdict):

    return {
        "event_id": f"d{number}",
        "user_id": "u1",
        "platform": "Codeforces",
        "contest_id": "c1",
        "problem_id": f"p{number}",
        "submission_time": (
            f"2026-08-16T10:{number:02d}:00Z"
        ),
        "verdict": verdict,
        "topic": "graphs",
    }


def test_regression_detection(client):

    verdicts = [
        "AC",
        "WA",
        "AC",
    ]

    for number, verdict in enumerate(
        verdicts,
        start=1,
    ):

        response = client.post(
            "/events",
            json=make_event(
                number,
                verdict,
            ),
        )

        assert response.status_code == 200

    state = client.get(
        "/users/u1/topics/graphs/state"
    ).json()

    assert state["drift_status"] == "REGRESSION"