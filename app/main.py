from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import api_router
from app.core.config import get_settings
from app.infrastructure.qdrant import ensure_collection
from app.infrastructure.redis import close_redis_client


@asynccontextmanager
async def lifespan(_app: FastAPI):
    ensure_collection()
    yield
    await close_redis_client()


settings = get_settings()

app = FastAPI(
    title="AI Assistant Orchestrator",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(api_router)


@app.get("/health", tags=["system"])
async def healthcheck():
    return {"status": "ok", "environment": settings.env}
