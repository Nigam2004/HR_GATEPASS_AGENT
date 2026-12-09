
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

def document_workflow_thread(
        thread_id:str,
        values:dict,
        next_steps:list
):
    return{
        "thread_id":thread_id,
        "values":values,
        "next_steps":next_steps,
        "created_at": datetime.now(timezone.utc)

    }
