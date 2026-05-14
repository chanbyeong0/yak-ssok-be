from fastapi import APIRouter, Depends, Response, status

from app.api import get_current_user
from app.models import User
from app.schemas import ReminderCreate, ReminderRead, ReminderUpdate
from app.services import reminder_service


router = APIRouter(prefix="/reminders", tags=["reminders"])


@router.post("", response_model=ReminderRead, status_code=status.HTTP_201_CREATED)
async def create_reminder(
    payload: ReminderCreate,
    current_user: User = Depends(get_current_user),
) -> ReminderRead:
    reminder = await reminder_service.create_reminder(current_user, payload)
    return ReminderRead.from_document(reminder)


@router.get("", response_model=list[ReminderRead])
async def list_reminders(
    current_user: User = Depends(get_current_user),
) -> list[ReminderRead]:
    reminders = await reminder_service.list_reminders(current_user)
    return [ReminderRead.from_document(r) for r in reminders]


@router.get("/{reminder_id}", response_model=ReminderRead)
async def get_reminder(
    reminder_id: str,
    current_user: User = Depends(get_current_user),
) -> ReminderRead:
    reminder = await reminder_service.get_reminder(current_user, reminder_id)
    return ReminderRead.from_document(reminder)


@router.patch("/{reminder_id}", response_model=ReminderRead)
async def update_reminder(
    reminder_id: str,
    payload: ReminderUpdate,
    current_user: User = Depends(get_current_user),
) -> ReminderRead:
    reminder = await reminder_service.update_reminder(current_user, reminder_id, payload)
    return ReminderRead.from_document(reminder)


@router.delete("/{reminder_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_reminder(
    reminder_id: str,
    current_user: User = Depends(get_current_user),
) -> Response:
    await reminder_service.delete_reminder(current_user, reminder_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
