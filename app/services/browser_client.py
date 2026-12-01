import httpx

BROWSER_AGENT_URL = "http://127.0.0.1:8001"


async def start_browser_agent(
    document_thread_id: str,
    worker_profile: dict
):
    payload = {
        "document_thread_id": document_thread_id,
        "worker_profile": worker_profile
    }

    async with httpx.AsyncClient(timeout=60.0) as client:

        response = await client.post(
            f"{BROWSER_AGENT_URL}/sessions/start",
            json=payload
        )

        response.raise_for_status()

        return response.json()