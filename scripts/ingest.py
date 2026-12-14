"""Chunk and embed shop policy files into pgvector once."""

import asyncio
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import func, select

from app.db.session import SessionLocal, engine
from app.integrations.embeddings.client import embed
from app.modules.knowledge.models import KnowledgeChunk

DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "knowledge"


def chunks(text: str, size: int = 700) -> list[str]:
    paragraphs = [p.strip() for p in text.splitlines() if p.strip() and not p.startswith("#")]
    result, current = [], ""
    for paragraph in paragraphs:
        if current and len(current) + len(paragraph) > size:
            result.append(current)
            current = ""
        current = f"{current} {paragraph}".strip()
    if current:
        result.append(current)
    return result


async def main() -> None:
    async with SessionLocal() as session:
        existing = await session.scalar(
            select(func.count()).select_from(KnowledgeChunk)
        )
        if existing:
            print("Policy documents already indexed; skipping ingestion.")
        else:
            for path in sorted(DATA_DIR.glob("*.md")):
                for content in chunks(path.read_text(encoding="utf-8")):
                    session.add(
                        KnowledgeChunk(
                            source_title=path.stem.replace("-", " ").title(),
                            content=content,
                            embedding=await embed(content, passage=True),
                        )
                    )
            await session.commit()
            print("Policy documents embedded and indexed.")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
