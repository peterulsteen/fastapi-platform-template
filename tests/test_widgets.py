from __future__ import annotations

from collections.abc import AsyncGenerator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from fastapi_platform_template.api.deps import get_session
from fastapi_platform_template.main import create_app
from fastapi_platform_template.models import Base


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
    app.state.db_sessionmaker = session_factory

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac

    await engine.dispose()


@pytest.mark.anyio
async def test_readyz_with_database(client: AsyncClient) -> None:
    response = await client.get("/readyz")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["db_status"] == "ok"


@pytest.mark.anyio
async def test_create_widget_returns_201(client: AsyncClient) -> None:
    response = await client.post("/api/widgets", json={"name": "Acme"})
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Acme"
    assert isinstance(body["id"], int)
    assert "created_at" in body
    assert "updated_at" in body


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
    assert "items" in body
    assert "total" in body
    assert any(w["name"] == "Sprocket" for w in body["items"])


@pytest.mark.anyio
async def test_list_widgets_pagination(client: AsyncClient) -> None:
    for name in ["Alpha", "Beta", "Gamma"]:
        await client.post("/api/widgets", json={"name": name})

    response = await client.get("/api/widgets?limit=2&offset=0")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 3
    assert len(body["items"]) == 2
    assert body["offset"] == 0
    assert body["limit"] == 2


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
    assert body["error"]["code"] == "not_found"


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
    assert body["error"]["code"] == "not_found"


@pytest.mark.anyio
async def test_update_widget_returns_200(client: AsyncClient) -> None:
    created = await client.post("/api/widgets", json={"name": "Original"})
    widget_id = created.json()["id"]

    response = await client.patch(f"/api/widgets/{widget_id}", json={"name": "Updated"})
    assert response.status_code == 200
    assert response.json()["name"] == "Updated"


@pytest.mark.anyio
async def test_update_widget_not_found(client: AsyncClient) -> None:
    response = await client.patch("/api/widgets/99999", json={"name": "Ghost"})
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


@pytest.mark.anyio
async def test_update_widget_empty_name_is_rejected(client: AsyncClient) -> None:
    created = await client.post("/api/widgets", json={"name": "Valid"})
    widget_id = created.json()["id"]

    response = await client.patch(f"/api/widgets/{widget_id}", json={"name": ""})
    assert response.status_code == 422


@pytest.mark.anyio
async def test_update_widget_no_fields_is_rejected(client: AsyncClient) -> None:
    created = await client.post("/api/widgets", json={"name": "Valid"})
    widget_id = created.json()["id"]

    response = await client.patch(f"/api/widgets/{widget_id}", json={})
    assert response.status_code == 400
