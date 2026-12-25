import pytest
from fastapi.testclient import TestClient

from app import create_app


@pytest.fixture
def client(tmp_path):
    config = tmp_path / "config.json"
    config.write_text('{"stock":{"A":5}}', encoding="utf-8")
    return TestClient(create_app(config))


def reserve(client, rid="r1", sku="A", quantity=5):
    body = {"id": rid, "sku": sku, "quantity": quantity}
    return client.post("/reservations", json=body)


def state(client):
    response = client.get("/state")
    assert response.status_code == 200
    return response.json()


def test_initial_state(client):
    assert state(client) == {"available": {"A": 5}, "active_ids": []}


def test_reserve_and_cancel(client):
    response = reserve(client)
    assert (response.status_code, response.json()) == (201, {"id": "r1"})
    assert state(client) == {"available": {"A": 0}, "active_ids": ["r1"]}

    response = client.delete("/reservations/r1")
    assert (response.status_code, response.content) == (204, b"")
    assert state(client) == {"available": {"A": 5}, "active_ids": []}


@pytest.mark.parametrize(
    ("rid", "sku", "quantity", "status", "code"),
    [
        ("r0", "B", 0, 409, "duplicate_id"),
        ("r2", "B", 0, 404, "unknown_sku"),
        ("r2", "A", 0, 422, "invalid_quantity"),
        ("r2", "A", 6, 409, "insufficient_stock"),
    ],
)
def test_reserve_errors_keep_state(client, rid, sku, quantity, status, code):
    reserve(client, "r0", quantity=1)
    before = state(client)

    response = reserve(client, rid, sku, quantity)

    assert (response.status_code, response.json()) == (status, {"detail": code})
    assert state(client) == before


def test_cancel_not_active(client):
    response = client.delete("/reservations/nope")
    assert (response.status_code, response.json()) == (404, {"detail": "not_active"})
    assert state(client) == {"available": {"A": 5}, "active_ids": []}


def test_id_stays_used_after_cancel(client):
    reserve(client)
    client.delete("/reservations/r1")
    assert reserve(client).json() == {"detail": "duplicate_id"}


@pytest.mark.parametrize("missing", ["id", "sku", "quantity"])
def test_missing_field(client, missing):
    body = {"id": "r1", "sku": "A", "quantity": 1}
    del body[missing]
    response = client.post("/reservations", json=body)
    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)
    assert state(client) == {"available": {"A": 5}, "active_ids": []}


@pytest.mark.parametrize(
    "body",
    [
        {"id": "", "sku": "A", "quantity": 1},
        {"id": "плохой id", "sku": "A", "quantity": 1},
        {"id": "r1", "sku": "A", "quantity": "1"},
        {"id": "r1", "sku": "A", "quantity": 1.5},
    ],
)
def test_invalid_types(client, body):
    assert client.post("/reservations", json=body).status_code == 422


def test_broken_json(client):
    response = client.post(
        "/reservations",
        content="{oops",
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)


def test_control_scenario(client):
    assert reserve(client, "r1", quantity=5).status_code == 201

    response = reserve(client, "r2", quantity=1)
    assert (response.status_code, response.json()) == (
        409,
        {"detail": "insufficient_stock"},
    )
    assert state(client) == {"available": {"A": 0}, "active_ids": ["r1"]}

    assert client.delete("/reservations/r1").status_code == 204
    assert reserve(client, "r2", quantity=1).status_code == 201
    assert state(client) == {"available": {"A": 4}, "active_ids": ["r2"]}
