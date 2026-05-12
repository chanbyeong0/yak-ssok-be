from datetime import datetime, timezone

from app.models import RefreshToken


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


async def create_refresh_token(jti: str, user_id: str, expires_at: datetime) -> RefreshToken:
    refresh_token = RefreshToken(jti=jti, user_id=user_id, expires_at=expires_at)
    await refresh_token.insert()
    return refresh_token


async def get_active_refresh_token(jti: str) -> RefreshToken | None:
    return await RefreshToken.find_one(
        RefreshToken.jti == jti,
        RefreshToken.revoked_at == None,  # noqa: E711
        RefreshToken.expires_at > utc_now(),
    )


async def revoke_refresh_token(refresh_token: RefreshToken) -> RefreshToken:
    refresh_token.revoked_at = utc_now()
    await refresh_token.save()
    return refresh_token


async def revoke_refresh_token_by_jti(jti: str) -> bool:
    refresh_token = await get_active_refresh_token(jti)
    if refresh_token is None:
        return False

    await revoke_refresh_token(refresh_token)
    return True
