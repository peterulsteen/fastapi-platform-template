from __future__ import annotations

from collections.abc import AsyncGenerator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from fastapi_ecs_reference.api.deps import get_session
from fastapi_ecs_reference.main import create_app
from fastapi_ecs_reference.models import Base


@pytest.fixture
async def client() -> AsyncGenerator[AsyncClient]:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async def override_get_session():
        async with session_factory() as session:
            yield session

    app = create_app()
    app.dependency_overrides[get_session] = override_get_session

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac

    await engine.dispose()


@pytest.mark.anyio
async def test_create_widget_returns_201(client: AsyncClient) -> None:
    response = await client.post("/api/widgets", json={"name": "Acme"})
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Acme"
    assert isinstance(body["id"], int)
    assert "created_at" in body


@pytest.mark.anyio
async def test_create_widget_empty_name_is_rejected(client: AsyncClient) -> None:
    response = await client.post("/api/widgets", json={"name": ""})
    assert response.status_code == 422


@pytest.mark.anyio
async def test_create_widget_name_too_long_is_rejected(client: AsyncClient) -> None:
    response = await client.post("/api/widgets", json={"name": "x" * 256})
    assert response.status_code == 422


@pytest.mark.anyio
async def test_list_widgets_returns_seeded_widget(client: AsyncClient) -> None:
    await client.post("/api/widgets", json={"name": "Sprocket"})
    response = await client.get("/api/widgets")
    assert response.status_code == 200
    body = response.json()
    assert isinstance(body, list)
    assert any(w["name"] == "Sprocket" for w in body)


@pytest.mark.anyio
async def test_get_widget_by_id(client: AsyncClient) -> None:
    created = await client.post("/api/widgets", json={"name": "Gizmo"})
    widget_id = created.json()["id"]

    response = await client.get(f"/api/widgets/{widget_id}")
    assert response.status_code == 200
    assert response.json()["name"] == "Gizmo"


@pytest.mark.anyio
async def test_get_widget_not_found(client: AsyncClient) -> None:
    response = await client.get("/api/widgets/99999")
    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "http_error"


@pytest.mark.anyio
async def test_delete_widget_returns_204(client: AsyncClient) -> None:
    created = await client.post("/api/widgets", json={"name": "Doohickey"})
    widget_id = created.json()["id"]

    response = await client.delete(f"/api/widgets/{widget_id}")
    assert response.status_code == 204

    # Confirm it's gone
    gone = await client.get(f"/api/widgets/{widget_id}")
    assert gone.status_code == 404


@pytest.mark.anyio
async def test_delete_widget_not_found(client: AsyncClient) -> None:
    response = await client.delete("/api/widgets/99999")
    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "http_error"
