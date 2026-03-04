from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.routing import APIRouter

from fastapi_platform_template.api.errors import install_error_handlers
from fastapi_platform_template.api.healthz import router as healthz_router
from fastapi_platform_template.api.info import router as info_router
from fastapi_platform_template.api.readyz import router as readyz_router
from fastapi_platform_template.api.widgets import router as widgets_router
from fastapi_platform_template.db import (
    create_engine,
    create_sessionmaker,
    lifespan_db_connectivity_check,
)
from fastapi_platform_template.logging import configure_logging
from fastapi_platform_template.settings import get_settings
from fastapi_platform_template.telemetry import setup_telemetry


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    configure_logging(level=settings.log_level)
    logger = structlog.stdlib.get_logger("fastapi_platform_template")

    engine = create_engine(settings)
    app.state.db_sessionmaker = create_sessionmaker(engine) if engine is not None else None

    logger.info(
        "startup",
        app=settings.app_name,
        version=settings.app_version,
        env=settings.environment,
    )

    started = False
    try:
        async with lifespan_db_connectivity_check(engine):
            started = True
            yield
    except Exception:
        if not started:
            # Ping failed before the app could accept requests. Log a human-readable
            # message so ops can diagnose the issue without reading SQLAlchemy internals.
            logger.error(
                "database_unavailable",
                url=settings.database_url,
                hint="Check DATABASE_URL and that the database is reachable.",
                exc_info=True,
            )
        raise
    finally:
        if engine is not None:
            await engine.dispose()
        logger.info("shutdown")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    install_error_handlers(app)
    setup_telemetry(app, settings)

    # Probes are top-level (no /api prefix) — Kubernetes convention.
    app.include_router(healthz_router, tags=["probes"])
    app.include_router(readyz_router, tags=["probes"])

    api = APIRouter(prefix="/api")
    api.include_router(info_router, tags=["system"])
    api.include_router(widgets_router)
    app.include_router(api)

    @app.get("/")
    async def root() -> dict[str, str]:
        return {"message": "Hello, world!"}

    return app


app = create_app()
