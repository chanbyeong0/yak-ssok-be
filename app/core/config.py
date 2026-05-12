from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "yak-ssok-be"
    APP_ENV: str = "development"
    APP_PORT: int = 8000
    API_V1_PREFIX: str = "/api/v1"

    MONGO_URI: str = "mongodb://root:example@localhost:27017"
    MONGO_DB_NAME: str = "yak_ssok"

    JWT_SECRET_KEY: str = "please-change-to-a-long-random-secret"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    DEFAULT_PHONE_REGION: str = "KR"

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True)


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
