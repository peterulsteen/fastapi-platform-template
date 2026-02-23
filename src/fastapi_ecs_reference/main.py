from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI
from fastapi.routing import APIRouter

from fastapi_ecs_reference.api.errors import install_error_handlers
from fastapi_ecs_reference.api.health import router as health_router
from fastapi_ecs_reference.api.info import router as info_router
from fastapi_ecs_reference.db import create_engine, lifespan_db_connectivity_check
from fastapi_ecs_reference.logging import configure_logging
from fastapi_ecs_reference.settings import get_settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    configure_logging(level=settings.log_level)
    logger = structlog.stdlib.get_logger("fastapi_ecs_reference")

    engine = create_engine(settings)
    logger.info(
        "startup",
        app=settings.app_name,
        version=settings.app_version,
        env=settings.environment,
    )
    try:
        async with lifespan_db_connectivity_check(engine):
            yield
    finally:
        logger.info("shutdown")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        lifespan=lifespan,
    )

    install_error_handlers(app)

    api = APIRouter(prefix="/api")
    api.include_router(health_router, tags=["system"])
    api.include_router(info_router, tags=["system"])
    app.include_router(api)

    @app.get("/")
    async def root() -> dict[str, str]:
        return {"message": "Hello, world!"}

    return app


app = create_app()
