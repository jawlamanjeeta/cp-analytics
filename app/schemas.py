from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class EventCreate(BaseModel):
    event_id: str = Field(min_length=1)
    user_id: str = Field(min_length=1)
    platform: str = Field(min_length=1)
    contest_id: str = Field(min_length=1)
    problem_id: str = Field(min_length=1)
    submission_time: datetime
    verdict: Literal["AC", "WA", "TLE"]
    topic: str = Field(min_length=1)

    @field_validator("submission_time")
    @classmethod
    def require_timezone(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            raise ValueError(
                "submission_time must include a timezone, e.g. Z"
            )

        return value.astimezone(timezone.utc)


class EventResponse(BaseModel):
    status: str
    event_id: str


class UserStateResponse(BaseModel):
    user_id: str
    topic: str
    skill_score: float
    drift_status: str
    submissions: int


class AuditResponse(BaseModel):
    audit_id: int
    event_id: str
    user_id: str
    topic: str
    timestamp: str
    old_skill_score: float
    new_skill_score: float
    reason_for_change: str
    created_at: str