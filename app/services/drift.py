def detect_drift(scores: list[float], events: list) -> tuple[str, str]:
    if len(events) < 3:
        return (
            "STABLE",
            "Insufficient submissions for drift detection",
        )

    if events[-1].verdict != "AC":
        return (
            "STABLE",
            "Last submission was not AC",
        )

    baseline = scores[-3]
    current = scores[-1]

    if baseline <= 0:
        return (
            "STABLE",
            "Baseline skill score is zero",
        )

    drop = ((baseline - current) / baseline) * 100

    if drop >= 20.0:
        return (
            "REGRESSION",
            f"Skill score dropped by {drop:.2f}% over the last 3 submissions",
        )

    return (
        "STABLE",
        f"Skill score drop was {max(drop, 0):.2f}% over the last 3 submissions",
    )