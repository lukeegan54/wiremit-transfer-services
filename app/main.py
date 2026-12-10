"""Application factory. Run with:  uvicorn app.main:create_app --factory"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import Settings
from app.db import create_pool
from app.errors import register_error_handlers
from app.routers import customers, health, transfers


@asynccontextmanager
async def lifespan(app: FastAPI):
    pool = create_pool(app.state.settings)
    pool.open()  # does not block on an unreachable database
    app.state.pool = pool
    try:
        yield
    finally:
        pool.close()


def create_app(settings: Settings | None = None) -> FastAPI:
    app = FastAPI(title="Wiremit Transfers Service", version="0.1.0", lifespan=lifespan)
    app.state.settings = settings or Settings.from_env()
    register_error_handlers(app)
    app.include_router(health.router)
    app.include_router(transfers.router)
    app.include_router(customers.router)
    return app
