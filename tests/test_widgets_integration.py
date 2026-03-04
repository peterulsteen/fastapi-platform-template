"""
Integration tests for the widgets API against a real Postgres database.

These tests require a running Postgres instance. Start one locally with:

    docker compose --env-file .env.shared up -d postgres

The test database is created automatically if it does not already exist.
Set FASTAPI_PLATFORM_TEMPLATE_DATABASE_URL to override the default connection URL.
"""

from __future__ import annotations

import os
from collections.abc import AsyncGenerator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    create_async_engine,
)

from fastapi_platform_template.api.deps import get_session
from fastapi_platform_template.main import create_app
from fastapi_platform_template.models import Base, Widget

TEST_DB_URL = os.getenv(
    "FASTAPI_PLATFORM_TEMPLATE_DATABASE_URL",
    "postgresql+asyncpg://postgres:postgres@localhost:5432/test",
)


@pytest.fixture(scope="session")
def anyio_backend() -> str:
    return "asyncio"


async def _ensure_test_database() -> None:
    """Create the test database if it does not already exist."""
    url = make_url(TEST_DB_URL)
    db_name = url.database or "test"
    admin_engine = create_async_engine(
        url.set(database="postgres"),
        isolation_level="AUTOCOMMIT",
    )
    try:
        async with admin_engine.connect() as conn:
            exists = await conn.scalar(
                text("SELECT 1 FROM pg_database WHERE datname = :name"),
                {"name": db_name},
            )
            if not exists:
                await conn.execute(text(f'CREATE DATABASE "{db_name}"'))
    finally:
        await admin_engine.dispose()


@pytest.fixture(scope="session")
async def engine() -> AsyncGenerator[AsyncEngine]:
    try:
        await _ensure_test_database()
    except Exception:
        pytest.skip("Postgres not available")

    test_engine = create_async_engine(TEST_DB_URL, echo=False)
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield test_engine

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await test_engine.dispose()


@pytest.fixture
async def db_session(engine: AsyncEngine) -> AsyncGenerator[AsyncSession]:
    """Wrap each test in a transaction that is rolled back on completion."""
    conn = await engine.connect()
    await conn.begin()
    session = AsyncSession(
        bind=conn,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint",
    )
    try:
        yield session
    finally:
        await session.close()
        await conn.rollback()
        await conn.close()


@pytest.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient]:
    async def override_get_session() -> AsyncGenerator[AsyncSession]:
        yield db_session

    app = create_app()
    app.dependency_overrides[get_session] = override_get_session
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


@pytest.mark.anyio
async def test_create_widget_persists_to_db(client: AsyncClient, db_session: AsyncSession) -> None:
    response = await client.post("/api/widgets", json={"name": "Persisted"})
    assert response.status_code == 201
    widget_id = response.json()["id"]

    widget = await db_session.get(Widget, widget_id)
    assert widget is not None
    assert widget.name == "Persisted"


@pytest.mark.anyio
async def test_list_widgets_returns_seeded_rows(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    db_session.add(Widget(name="Alpha"))
    db_session.add(Widget(name="Beta"))
    await db_session.flush()

    response = await client.get("/api/widgets")
    assert response.status_code == 200
    body = response.json()
    names = [w["name"] for w in body["items"]]
    assert "Alpha" in names
    assert "Beta" in names
    assert body["total"] == 2


@pytest.mark.anyio
async def test_get_widget_by_id(client: AsyncClient, db_session: AsyncSession) -> None:
    widget = Widget(name="Gizmo")
    db_session.add(widget)
    await db_session.flush()

    response = await client.get(f"/api/widgets/{widget.id}")
    assert response.status_code == 200
    assert response.json()["name"] == "Gizmo"


@pytest.mark.anyio
async def test_patch_widget_updates_db_row(client: AsyncClient, db_session: AsyncSession) -> None:
    widget = Widget(name="Old Name")
    db_session.add(widget)
    await db_session.flush()

    response = await client.patch(f"/api/widgets/{widget.id}", json={"name": "New Name"})
    assert response.status_code == 200

    await db_session.refresh(widget)
    assert widget.name == "New Name"


@pytest.mark.anyio
async def test_delete_widget_removes_db_row(client: AsyncClient, db_session: AsyncSession) -> None:
    widget = Widget(name="Doomed")
    db_session.add(widget)
    await db_session.flush()
    widget_id = widget.id

    response = await client.delete(f"/api/widgets/{widget_id}")
    assert response.status_code == 204

    db_session.expire_all()
    deleted = await db_session.get(Widget, widget_id)
    assert deleted is None


@pytest.mark.anyio
async def test_get_deleted_widget_returns_404(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    widget = Widget(name="Gone")
    db_session.add(widget)
    await db_session.flush()
    widget_id = widget.id

    await client.delete(f"/api/widgets/{widget_id}")

    response = await client.get(f"/api/widgets/{widget_id}")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "http_error"


@pytest.mark.anyio
async def test_list_widgets_pagination(client: AsyncClient, db_session: AsyncSession) -> None:
    for name in ["One", "Two", "Three"]:
        db_session.add(Widget(name=name))
    await db_session.flush()

    response = await client.get("/api/widgets?limit=2&offset=0")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 3
    assert len(body["items"]) == 2
    assert body["offset"] == 0
    assert body["limit"] == 2
