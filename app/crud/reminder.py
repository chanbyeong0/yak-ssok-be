from datetime import datetime, timezone

from beanie import PydanticObjectId
from pymongo import ASCENDING

from app.models import Medication, Reminder


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


async def create_reminder(
    *,
    user_id: str,
    medications: list[Medication],
    times: list[str],
    days_of_week: list[int],
    memo: str | None,
) -> Reminder:
    reminder = Reminder(
        user_id=user_id,
        medications=medications,
        times=times,
        days_of_week=days_of_week,
        memo=memo,
    )
    await reminder.insert()
    return reminder


async def list_reminders_for_user(user_id: str) -> list[Reminder]:
    return (
        await Reminder.find(Reminder.user_id == user_id)
        .sort((Reminder.created_at, ASCENDING))
        .to_list()
    )


async def get_reminder_for_user(reminder_id: str, user_id: str) -> Reminder | None:
    if not PydanticObjectId.is_valid(reminder_id):
        return None
    reminder = await Reminder.get(PydanticObjectId(reminder_id))
    if reminder is None or reminder.user_id != user_id:
        return None
    return reminder


async def update_reminder(reminder: Reminder, updates: dict) -> Reminder:
    for field, value in updates.items():
        setattr(reminder, field, value)
    reminder.updated_at = utc_now()
    await reminder.save()
    return reminder


async def delete_reminder(reminder: Reminder) -> None:
    await reminder.delete()
