from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

from app.core.config import Settings, get_settings
from app.core.exceptions import register_exception_handlers
from app.db.session import SessionDep
from app.modules.auth.controllers import router as auth_router
from app.modules.orders.controllers import router as orders_router
from app.modules.chat.controllers import router as chat_router
from app.mcp_server import mcp
from app.modules.catalog.routes import router as catalog_router
from app.modules.catalog.controllers import admin_router


@asynccontextmanager
async def lifespan(_app):
    async with mcp.session_manager.run():
        yield


app = FastAPI(title=get_settings().APP_NAME, version="1.0.0", lifespan=lifespan)
register_exception_handlers(app)
STATIC_DIR = Path(__file__).parent / "static"

app.include_router(catalog_router, prefix="/api/v1")
app.include_router(admin_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(orders_router, prefix="/api/v1")
app.include_router(chat_router, prefix="/api/v1")
app.mount("/mcp", mcp.streamable_http_app())
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
async def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
async def health(settings: Settings = Depends(get_settings)) -> dict[str, str]:
    return {"status": "ok", "app": settings.APP_NAME}


@app.get("/health/db")
async def health_db(session: SessionDep) -> dict[str, str]:
    result = await session.execute(text("SELECT version();"))
    version = result.scalar_one()

    ext = await session.execute(
        text("SELECT extname FROM pg_extension WHERE extname = 'vector';")
    )
    has_vector = ext.scalar_one_or_none() is not None

    return {
        "database": "connected",
        "version": version,
        "has_vector": "yes" if has_vector else "no",
    }
