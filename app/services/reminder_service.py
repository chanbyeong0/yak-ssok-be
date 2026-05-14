from app.core import AppError, REMINDER_NOT_FOUND
from app.crud import (
    create_reminder as create_reminder_in_db,
    delete_reminder as delete_reminder_in_db,
    get_reminder_for_user,
    list_reminders_for_user,
    update_reminder as update_reminder_in_db,
)
from app.models import Medication, Reminder, User
from app.schemas import ReminderCreate, ReminderUpdate


async def create_reminder(user: User, payload: ReminderCreate) -> Reminder:
    medications = [
        Medication(name=m.name, dosage=m.dosage) for m in payload.medications
    ]
    return await create_reminder_in_db(
        user_id=str(user.id),
        medications=medications,
        times=payload.times,
        days_of_week=payload.days_of_week,
        memo=payload.memo,
    )


async def list_reminders(user: User) -> list[Reminder]:
    return await list_reminders_for_user(str(user.id))


async def get_reminder(user: User, reminder_id: str) -> Reminder:
    reminder = await get_reminder_for_user(reminder_id, str(user.id))
    if reminder is None:
        raise AppError.from_code(REMINDER_NOT_FOUND)
    return reminder


async def update_reminder(
    user: User, reminder_id: str, payload: ReminderUpdate
) -> Reminder:
    reminder = await get_reminder(user, reminder_id)
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        return reminder
    if "medications" in updates and updates["medications"] is not None:
        updates["medications"] = [Medication(**m) for m in updates["medications"]]
    return await update_reminder_in_db(reminder, updates)


async def delete_reminder(user: User, reminder_id: str) -> None:
    reminder = await get_reminder(user, reminder_id)
    await delete_reminder_in_db(reminder)
