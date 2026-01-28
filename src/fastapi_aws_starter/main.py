import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.routing import APIRouter

from fastapi_aws_starter.api.errors import install_error_handlers
from fastapi_aws_starter.api.health import router as health_router
from fastapi_aws_starter.api.info import router as info_router
from fastapi_aws_starter.db import create_engine, lifespan_db_connectivity_check
from fastapi_aws_starter.logging import configure_logging
from fastapi_aws_starter.settings import get_settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    configure_logging(level=settings.log_level)
    logger = logging.getLogger("fastapi_aws_starter")

    engine = create_engine(settings)
    logger.info(
        "startup",
        extra={
            "app": settings.app_name,
            "version": settings.app_version,
            "env": settings.environment,
        },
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
