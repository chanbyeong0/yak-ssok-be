"""One-shot migration: convert legacy `name: str` reminders to `medications: [{name, dosage}]`.

Run from `be/` directory:

    python -m scripts.migrate_reminders_to_medications

Idempotent: skips documents that already have a `medications` array.
"""

import asyncio

from pymongo import AsyncMongoClient
from pymongo.server_api import ServerApi

from app.core import settings


async def migrate() -> None:
    client = AsyncMongoClient(settings.mongo_uri_safe, server_api=ServerApi("1"))
    db = client[settings.MONGO_DB_NAME]
    collection = db["reminders"]

    migrated = 0
    async for doc in collection.find({"medications": {"$exists": False}}):
        legacy_name = doc.get("name")
        if not legacy_name:
            continue
        await collection.update_one(
            {"_id": doc["_id"]},
            {
                "$set": {
                    "medications": [{"name": legacy_name, "dosage": "1정"}],
                },
                "$unset": {"name": ""},
            },
        )
        migrated += 1

    print(f"Migrated {migrated} reminder(s) to medications schema")
    await client.close()


if __name__ == "__main__":
    asyncio.run(migrate())
