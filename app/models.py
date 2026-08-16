from dataclasses import dataclass


@dataclass(frozen=True)
class Event:
    event_id: str
    user_id: str
    platform: str
    contest_id: str
    problem_id: str
    submission_time: str
    verdict: str
    topic: str
    received_at: str

    @classmethod
    def from_row(cls, row):
        return cls(**dict(row))