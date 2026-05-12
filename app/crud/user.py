from datetime import datetime, timezone

from beanie import PydanticObjectId

from app.models import User


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


async def get_user_by_id(user_id: str) -> User | None:
    if not PydanticObjectId.is_valid(user_id):
        return None
    return await User.get(PydanticObjectId(user_id))


async def get_user_by_phone_number(phone_number: str) -> User | None:
    return await User.find_one(User.phone_number == phone_number)


async def create_user(phone_number: str, hashed_password: str, name: str) -> User:
    user = User(
        phone_number=phone_number,
        hashed_password=hashed_password,
        name=name,
    )
    await user.insert()
    return user


async def touch_user(user: User) -> User:
    user.updated_at = utc_now()
    await user.save()
    return user
