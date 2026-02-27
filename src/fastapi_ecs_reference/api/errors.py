from __future__ import annotations

import structlog
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = structlog.stdlib.get_logger(__name__)


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        logger.info(
            "validation_error",
            path=request.url.path,
            details=exc.errors(),
        )
        # exc.errors() exposes Pydantic's raw field-level detail (paths, types,
        # validator names). This is intentional for an internal API where full
        # error context aids debugging. If this API is ever public-facing,
        # strip or sanitise exc.errors() to avoid leaking implementation details.
        return JSONResponse(
            status_code=422,
            content={
                "error": {
                    "code": "validation_error",
                    "message": "Request validation failed",
                    "details": exc.errors(),
                }
            },
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        logger.info(
            "http_error",
            path=request.url.path,
            status_code=exc.status_code,
            detail=exc.detail,
        )
        # Keep a stable envelope across all error responses.
        # `details` is optional and omitted when not present.
        # TODO: map status codes to specific error codes (e.g. "not_found", "forbidden")
        # so clients can branch programmatically without inspecting the HTTP status.
        payload = {"error": {"code": "http_error", "message": exc.detail}}
        return JSONResponse(status_code=exc.status_code, content=payload)

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.error(
            "unhandled_exception",
            path=request.url.path,
            exc_info=True,
        )
        return JSONResponse(
            status_code=500,
            content={"error": {"code": "internal_error", "message": "Internal server error"}},
        )
