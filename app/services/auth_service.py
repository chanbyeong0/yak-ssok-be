from pymongo.errors import DuplicateKeyError

from app.core import (
    AppError,
    INACTIVE_USER,
    INVALID_CREDENTIALS,
    INVALID_REFRESH_TOKEN,
    PHONE_NUMBER_ALREADY_REGISTERED,
)
from app.core.security import (
    create_access_token,
    create_refresh_token as issue_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.crud import (
    create_refresh_token as store_refresh_token,
    create_user,
    get_active_refresh_token,
    get_user_by_id,
    get_user_by_phone_number,
    revoke_refresh_token,
    revoke_refresh_token_by_jti,
)
from app.models import User
from app.schemas import TokenPair, UserCreate, UserLogin


async def signup(user_in: UserCreate) -> User:
    existing_user = await get_user_by_phone_number(user_in.phone_number)
    if existing_user is not None:
        raise AppError.from_code(PHONE_NUMBER_ALREADY_REGISTERED)

    try:
        return await create_user(
            phone_number=user_in.phone_number,
            hashed_password=hash_password(user_in.password),
            name=user_in.name,
        )
    except DuplicateKeyError:
        raise AppError.from_code(PHONE_NUMBER_ALREADY_REGISTERED)


async def login(credentials: UserLogin) -> TokenPair:
    user = await get_user_by_phone_number(credentials.phone_number)
    if user is None or not verify_password(credentials.password, user.hashed_password):
        raise AppError.from_code(INVALID_CREDENTIALS)

    if not user.is_active:
        raise AppError.from_code(INACTIVE_USER)

    return await _issue_token_pair(user)


async def refresh(refresh_token: str) -> TokenPair:
    payload = _decode_refresh_payload(refresh_token)
    token_id = payload["jti"]
    user_id = payload["sub"]

    stored_token = await get_active_refresh_token(token_id)
    if stored_token is None or stored_token.user_id != user_id:
        raise AppError.from_code(INVALID_REFRESH_TOKEN)

    user = await get_user_by_id(user_id)
    if user is None or not user.is_active:
        raise AppError.from_code(INVALID_REFRESH_TOKEN)

    await revoke_refresh_token(stored_token)
    return await _issue_token_pair(user)


async def logout(refresh_token: str) -> None:
    payload = _decode_refresh_payload(refresh_token)
    await revoke_refresh_token_by_jti(payload["jti"])


async def _issue_token_pair(user: User) -> TokenPair:
    user_id = str(user.id)
    access_token = create_access_token(subject=user_id)
    refresh_token, token_id, expires_at = issue_refresh_token(subject=user_id)
    await store_refresh_token(jti=token_id, user_id=user_id, expires_at=expires_at)
    return TokenPair(access_token=access_token, refresh_token=refresh_token)


def _decode_refresh_payload(token: str) -> dict:
    try:
        payload = decode_token(token)
    except ValueError:
        raise AppError.from_code(INVALID_REFRESH_TOKEN)

    if payload.get("type") != "refresh" or not payload.get("sub") or not payload.get("jti"):
        raise AppError.from_code(INVALID_REFRESH_TOKEN)

    return payload
