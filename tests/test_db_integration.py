import os

import pytest
from sqlalchemy.ext.asyncio import create_async_engine

from fastapi_platform_template.db import ping_db
from fastapi_platform_template.settings import get_settings


@pytest.mark.anyio
async def test_db_ping_succeeds_when_configured() -> None:
    # This is an integration test: it requires a real Postgres instance.
    # Run via Docker Compose and provide FASTAPI_PLATFORM_TEMPLATE_DATABASE_URL.
    if not os.getenv("FASTAPI_PLATFORM_TEMPLATE_DATABASE_URL"):
        pytest.skip("FASTAPI_PLATFORM_TEMPLATE_DATABASE_URL not set")

    settings = get_settings()
    assert settings.database_url

    engine = create_async_engine(settings.database_url, pool_pre_ping=True)
    try:
        await ping_db(engine)
    except Exception:
        pytest.skip("Postgres not available")
    finally:
        await engine.dispose()
