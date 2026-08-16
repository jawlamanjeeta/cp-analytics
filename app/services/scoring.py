from app.models import Event


WINDOW_SIZE = 5


def calculate_skill_score(events: list[Event]) -> float:
    """
    Deterministic MVP scoring rule:

    AC  = 100
    WA  = 0
    TLE = 0

    Skill score = average score of the latest 5
    canonical submissions.
    """

    window = events[-WINDOW_SIZE:]

    if not window:
        return 0.0

    score = sum(
        100.0 if event.verdict == "AC" else 0.0
        for event in window
    )

    return round(score / len(window), 2)


def build_score_history(events: list[Event]) -> list[float]:
    return [
        calculate_skill_score(events[:index])
        for index in range(1, len(events) + 1)
    ]