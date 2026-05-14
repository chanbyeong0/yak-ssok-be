from beanie import init_beanie
from pymongo import AsyncMongoClient
from pymongo.server_api import ServerApi

from app.core import settings
from app.models import RefreshToken, Reminder, User


mongo_client: AsyncMongoClient | None = None


async def init_db() -> None:
    global mongo_client
    mongo_client = AsyncMongoClient(
        settings.mongo_uri_safe, server_api=ServerApi("1")
    )
    await init_beanie(
        database=mongo_client[settings.MONGO_DB_NAME],
        document_models=[User, RefreshToken, Reminder],
    )


async def close_db() -> None:
    if mongo_client is not None:
        await mongo_client.close()
