from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.server_api import ServerApi

from beanie import init_beanie

from app.core import settings
from app.models import RefreshToken, User


mongo_client: AsyncIOMotorClient | None = None


async def init_db() -> None:
    global mongo_client
    mongo_client = AsyncIOMotorClient(settings.MONGO_URI, server_api=ServerApi("1"))
    await init_beanie(
        database=mongo_client[settings.MONGO_DB_NAME],
        document_models=[User, RefreshToken],
    )


async def close_db() -> None:
    if mongo_client is not None:
        mongo_client.close()
