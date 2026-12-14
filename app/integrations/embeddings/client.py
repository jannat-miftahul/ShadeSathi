import httpx

from app.core.config import get_settings


async def embed(text: str, *, passage: bool = False) -> list[float]:
    settings = get_settings()
    if settings.EMBEDDING_PROVIDER == "openai":
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                settings.EMBEDDING_BASE_URL.rstrip("/") + "/embeddings",
                headers={
                    "Authorization": f"Bearer {settings.LLM_API_KEY.get_secret_value()}"
                },
                json={
                    "model": settings.EMBEDDING_MODEL,
                    "input": text,
                    "dimensions": settings.EMBEDDING_DIMENSION,
                },
            )
            response.raise_for_status()
            data = response.json()["data"][0]["embedding"]
    else:
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                settings.EMBEDDING_BASE_URL.rstrip("/") + "/embed",
                json={"inputs": ("passage: " if passage else "query: ") + text},
            )
            response.raise_for_status()
            data = response.json()
    vector = data[0] if data and isinstance(data[0], list) else data
    if len(vector) != settings.EMBEDDING_DIMENSION:
        raise ValueError("Embedding service returned an unexpected vector size")
    return vector
