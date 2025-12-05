from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # TODO: Temporary startup/shutdown hooks.
    # This will eventually hold DB/telemetry/etc. setup
    print("[startup] fastapi-aws-starter is starting up")
    try:
        yield
    finally:
        print("[shutdown] fastapi-aws-starter is shutting down")


def create_app() -> FastAPI:
    app = FastAPI(
        title="fastapi-aws-starter",
        version="0.1.0",
        lifespan=lifespan,
    )

    @app.get("/")
    async def root() -> dict[str, str]:
        return {"message": "Hello, world!"}
    return app


app = create_app()
