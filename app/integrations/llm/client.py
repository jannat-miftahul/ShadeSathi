import httpx

from app.core.config import get_settings


async def complete(messages: list[dict], tools: list[dict]) -> dict:
    settings = get_settings()
    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.post(
            f"{settings.LLM_BASE_URL.rstrip('/')}/chat/completions",
            headers={"Authorization": f"Bearer {settings.LLM_API_KEY.get_secret_value()}"},
            json={"model": settings.LLM_MODEL, "messages": messages, "tools": tools, "tool_choice": "auto"},
        )
        response.raise_for_status()
        return response.json()
