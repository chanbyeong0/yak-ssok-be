import os
from collections.abc import AsyncIterator

import pytest_asyncio
from httpx import ASGITransport, AsyncClient

os.environ.setdefault("MONGO_URI", "mongodb://root:example@localhost:27017")
os.environ.setdefault("MONGO_DB_NAME", "yak_ssok_test")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key")

from app.db.session import close_db, init_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models.refresh_token import RefreshToken  # noqa: E402
from app.models.user import User  # noqa: E402


@pytest_asyncio.fixture(scope="session", autouse=True)
async def db() -> AsyncIterator[None]:
    await init_db()
    yield
    await close_db()


@pytest_asyncio.fixture(autouse=True)
async def clean_db() -> AsyncIterator[None]:
    await User.delete_all()
    await RefreshToken.delete_all()
    yield
    await User.delete_all()
    await RefreshToken.delete_all()


@pytest_asyncio.fixture
async def client() -> AsyncIterator[AsyncClient]:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as async_client:
        yield async_client
