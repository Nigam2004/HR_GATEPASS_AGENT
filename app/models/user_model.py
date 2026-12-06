
from datetime import datetime, timezone

def user_document(
    name: str,
    email: str,
    password_hash: str
):

    return {
        "name": name,
        "email": email.lower(),
        "password_hash": password_hash,

        # Store all workflow thread IDs
        "thread_ids": [],

        "is_active": True,

        "created_at": datetime.now(timezone.utc)
    }
