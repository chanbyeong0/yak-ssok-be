import re
from functools import cached_property, lru_cache
from urllib.parse import quote_plus

from pydantic_settings import BaseSettings, SettingsConfigDict


_MONGO_URI_PATTERN = re.compile(
    r"^(?P<scheme>mongodb(?:\+srv)?://)"
    r"(?P<user>[^:@/?#]+):(?P<password>.+)@"
    r"(?P<rest>[^@]+)$"
)


def _normalize_mongo_uri(uri: str) -> str:
    """Percent-encode userinfo in a MongoDB URI when needed.

    pymongo rejects URIs whose username or password contain RFC 3986
    reserved characters (``@``, ``:``, ``/`` etc.). Many local setups
    inject passwords directly via environment variables, so we coerce
    them into a safe form here instead of failing at startup.
    """

    match = _MONGO_URI_PATTERN.match(uri)
    if not match:
        return uri

    user = match.group("user")
    password = match.group("password")
    rest = match.group("rest")

    safe_user = quote_plus(user, safe="")
    safe_password = quote_plus(password, safe="")
    if user == safe_user and password == safe_password:
        return uri

    return f"{match.group('scheme')}{safe_user}:{safe_password}@{rest}"


class Settings(BaseSettings):
    APP_NAME: str = "yak-ssok-be"
    APP_ENV: str = "development"
    APP_PORT: int = 8000
    API_V1_PREFIX: str = "/api/v1"

    MONGO_URI: str = "mongodb://yakssok_root:yakssok_mongo_2026@localhost:8917"
    MONGO_DB_NAME: str = "yak_ssok"

    JWT_SECRET_KEY: str = "please-change-to-a-long-random-secret"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    DEFAULT_PHONE_REGION: str = "KR"

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore",
    )

    @cached_property
    def mongo_uri_safe(self) -> str:
        return _normalize_mongo_uri(self.MONGO_URI)


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
