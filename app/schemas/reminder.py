import re
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models import Medication, Reminder


_TIME_PATTERN = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)$")


def _validate_time_string(value: str) -> str:
    cleaned = value.strip()
    if not _TIME_PATTERN.match(cleaned):
        raise ValueError("time must be in HH:MM 24-hour format")
    return cleaned


class MedicationIn(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    dosage: str = Field(default="1정", min_length=1, max_length=20)

    @field_validator("name", "dosage")
    @classmethod
    def strip_whitespace(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("must not be empty")
        return cleaned


class MedicationOut(BaseModel):
    name: str
    dosage: str

    model_config = ConfigDict(from_attributes=True)


class ReminderBase(BaseModel):
    medications: list[MedicationIn] = Field(min_length=1, max_length=20)
    times: list[str] = Field(min_length=1, max_length=12)
    days_of_week: list[int] = Field(default_factory=list, max_length=7)
    memo: str | None = Field(default=None, max_length=200)

    @field_validator("medications")
    @classmethod
    def validate_medications(cls, values: list[MedicationIn]) -> list[MedicationIn]:
        seen: set[str] = set()
        for med in values:
            if med.name in seen:
                raise ValueError(f"duplicate medication name: {med.name}")
            seen.add(med.name)
        return values

    @field_validator("times")
    @classmethod
    def validate_times(cls, values: list[str]) -> list[str]:
        normalized = [_validate_time_string(v) for v in values]
        # Sort + dedupe so the same time isn't registered twice.
        return sorted(set(normalized))

    @field_validator("days_of_week")
    @classmethod
    def validate_days_of_week(cls, values: list[int]) -> list[int]:
        for day in values:
            if not 0 <= day <= 6:
                raise ValueError("days_of_week must be in range 0-6 (Sun-Sat)")
        return sorted(set(values))


class ReminderCreate(ReminderBase):
    pass


class ReminderUpdate(BaseModel):
    medications: list[MedicationIn] | None = Field(
        default=None, min_length=1, max_length=20
    )
    times: list[str] | None = Field(default=None, min_length=1, max_length=12)
    days_of_week: list[int] | None = Field(default=None, max_length=7)
    memo: str | None = Field(default=None, max_length=200)
    is_active: bool | None = None

    @field_validator("medications")
    @classmethod
    def validate_medications(
        cls, values: list[MedicationIn] | None
    ) -> list[MedicationIn] | None:
        if values is None:
            return None
        seen: set[str] = set()
        for med in values:
            if med.name in seen:
                raise ValueError(f"duplicate medication name: {med.name}")
            seen.add(med.name)
        return values

    @field_validator("times")
    @classmethod
    def validate_times(cls, values: list[str] | None) -> list[str] | None:
        if values is None:
            return None
        normalized = [_validate_time_string(v) for v in values]
        return sorted(set(normalized))

    @field_validator("days_of_week")
    @classmethod
    def validate_days_of_week(cls, values: list[int] | None) -> list[int] | None:
        if values is None:
            return None
        for day in values:
            if not 0 <= day <= 6:
                raise ValueError("days_of_week must be in range 0-6 (Sun-Sat)")
        return sorted(set(values))


class ReminderRead(BaseModel):
    id: str
    user_id: str
    medications: list[MedicationOut]
    times: list[str]
    days_of_week: list[int]
    memo: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

    @classmethod
    def from_document(cls, reminder: Reminder) -> "ReminderRead":
        return cls(
            id=str(reminder.id),
            user_id=reminder.user_id,
            medications=[
                MedicationOut(name=m.name, dosage=m.dosage)
                for m in reminder.medications
            ],
            times=reminder.times,
            days_of_week=reminder.days_of_week,
            memo=reminder.memo,
            is_active=reminder.is_active,
            created_at=reminder.created_at,
            updated_at=reminder.updated_at,
        )
