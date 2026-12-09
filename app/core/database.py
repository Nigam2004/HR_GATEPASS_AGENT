import sqlite3
from functools import lru_cache
from pymongo import AsyncMongoClient
from app.core.config import settings
from langgraph.checkpoint.sqlite import SqliteSaver
from app.core.config import DATABASE_PATH

#sqlite db

@lru_cache(maxsize=1)
def get_checkpointer() -> SqliteSaver:
    """Create one persistent SQLite checkpointer for LangGraph."""
    connection = sqlite3.connect(
        str(DATABASE_PATH),
        check_same_thread=False,
    )
    checkpointer = SqliteSaver(connection)
    checkpointer.setup()
    return checkpointer



#Mongo DB
client = AsyncMongoClient(settings.MONGO_URI)

db = client[settings.MONGO_DB_NAME]


async def connect_database():

    await client.admin.command("ping")

    # Unique email
    await db.users.create_index(
        "email",
        unique=True
    )

    # Unique workflow thread ID
    await db.document_threads.create_index(
        "thread_id",
        unique=True
    )

    # User workflow history
    await db.workflows.create_index(
        [
            ("user_id", 1),
            ("created_at", -1)
        ]
    )


async def close_database():

    await client.close()
