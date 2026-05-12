from datetime import datetime

import phonenumbers
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core import settings
from app.models import User


def normalize_phone_number(value: str) -> str:
    try:
        parsed = phonenumbers.parse(value, settings.DEFAULT_PHONE_REGION)
    except phonenumbers.NumberParseException:
        raise ValueError("invalid phone number")

    if not phonenumbers.is_valid_number(parsed):
        raise ValueError("invalid phone number")

    return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)


class PhoneNumberMixin(BaseModel):
    phone_number: str

    @field_validator("phone_number")
    @classmethod
    def validate_phone_number(cls, value: str) -> str:
        return normalize_phone_number(value)


class UserCreate(PhoneNumberMixin):
    password: str = Field(min_length=8, max_length=128)
    name: str = Field(min_length=1, max_length=50)


class UserLogin(PhoneNumberMixin):
    password: str = Field(min_length=1, max_length=128)


class UserRead(BaseModel):
    id: str
    phone_number: str
    name: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

    @classmethod
    def from_document(cls, user: User) -> "UserRead":
        return cls(
            id=str(user.id),
            phone_number=user.phone_number,
            name=user.name,
            is_active=user.is_active,
            created_at=user.created_at,
        )
