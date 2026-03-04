from __future__ import annotations

import structlog
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text

router = APIRouter()

logger = structlog.stdlib.get_logger(__name__)


@router.get("/readyz")
async def readyz(request: Request) -> JSONResponse:
    factory = getattr(request.app.state, "db_sessionmaker", None)

    if factory is None:
        return JSONResponse(
            status_code=200,
            content={"status": "ok", "db_status": "not_configured"},
        )

    try:
        async with factory() as session:
            await session.execute(text("SELECT 1"))
    except Exception:
        logger.error("readyz_db_check_failed", exc_info=True)
        return JSONResponse(
            status_code=503,
            content={
                "error": {
                    "code": "service_unavailable",
                    "message": "Database is not reachable",
                }
            },
        )

    return JSONResponse(
        status_code=200,
        content={"status": "ok", "db_status": "ok"},
    )
