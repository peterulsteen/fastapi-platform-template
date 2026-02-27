from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from fastapi_ecs_reference.main import create_app


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(create_app()) as c:
        yield c


def test_root_returns_hello_world(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Hello, world!"}


def test_health_is_ok(client: TestClient) -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_info_has_expected_shape(client: TestClient) -> None:
    response = client.get("/api/info")
    assert response.status_code == 200
    body = response.json()
    assert set(body.keys()) == {"name", "version"}
    assert "environment" not in body
