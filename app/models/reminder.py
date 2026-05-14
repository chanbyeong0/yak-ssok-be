from datetime import datetime, timezone

from beanie import Document
from pydantic import BaseModel, Field
from pymongo import ASCENDING, IndexModel


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Medication(BaseModel):
    name: str
    dosage: str = "1정"


class Reminder(Document):
    user_id: str
    medications: list[Medication] = Field(default_factory=list)
    times: list[str] = Field(default_factory=list)
    days_of_week: list[int] = Field(default_factory=list)
    memo: str | None = None
    is_active: bool = True
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)

    class Settings:
        name = "reminders"
        indexes = [
            IndexModel([("user_id", ASCENDING), ("created_at", ASCENDING)]),
        ]
