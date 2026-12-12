"""In-process tests for app/main.py.

The API and E2E tests talk to a uvicorn subprocess, which coverage cannot see.
TestClient runs the app inside this process, so these tests count toward coverage.
"""
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def new_user(client):
    suffix = uuid4().hex[:10]
    payload = {
        "first_name": "Cov",
        "last_name": "Tester",
        "email": f"cov_{suffix}@example.com",
        "username": f"cov_{suffix}",
        "password": "SecurePass123!",
        "confirm_password": "SecurePass123!",
    }
    r = client.post("/auth/register", json=payload)
    assert r.status_code == 201, r.text
    r = client.post("/auth/login", json={"username": payload["username"], "password": payload["password"]})
    assert r.status_code == 200, r.text
    return payload, {"Authorization": f"Bearer {r.json()['access_token']}"}


def create(client, headers, calc_type="addition", inputs=(10, 5)):
    return client.post("/calculations", json={"type": calc_type, "inputs": list(inputs)}, headers=headers)


@pytest.mark.parametrize("path", [
    "/", "/login", "/register", "/dashboard",
    f"/dashboard/view/{uuid4()}", f"/dashboard/edit/{uuid4()}",
])
def test_pages_render(client, path):
    r = client.get(path)
    assert r.status_code == 200
    assert "text/html" in r.headers["content-type"]


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_register_duplicate_returns_400(client):
    payload, _ = new_user(client)
    r = client.post("/auth/register", json=payload)
    assert r.status_code == 400
    assert "already exists" in r.json()["detail"]


def test_login_wrong_password_returns_401(client):
    payload, _ = new_user(client)
    r = client.post("/auth/login", json={"username": payload["username"], "password": "WrongPass123!"})
    assert r.status_code == 401


def test_token_form_login(client):
    payload, _ = new_user(client)
    ok = client.post("/auth/token", data={"username": payload["username"], "password": payload["password"]})
    assert ok.status_code == 200 and ok.json()["token_type"] == "bearer"
    bad = client.post("/auth/token", data={"username": payload["username"], "password": "WrongPass123!"})
    assert bad.status_code == 401


def test_full_bread_cycle(client):
    _, headers = new_user(client)

    created = create(client, headers, "multiplication", (3, 4))
    assert created.status_code == 201 and created.json()["result"] == 12
    calc_id = created.json()["id"]

    assert [c["id"] for c in client.get("/calculations", headers=headers).json()] == [calc_id]
    assert client.get(f"/calculations/{calc_id}", headers=headers).json()["inputs"] == [3, 4]

    updated = client.put(f"/calculations/{calc_id}", json={"inputs": [5, 6]}, headers=headers)
    assert updated.status_code == 200 and updated.json()["result"] == 30

    unchanged = client.put(f"/calculations/{calc_id}", json={}, headers=headers)   # no inputs: skips recompute
    assert unchanged.status_code == 200 and unchanged.json()["result"] == 30

    assert client.delete(f"/calculations/{calc_id}", headers=headers).status_code == 204
    assert client.get(f"/calculations/{calc_id}", headers=headers).status_code == 404


def test_create_domain_error_returns_400(client):
    _, headers = new_user(client)
    assert create(client, headers, "exponentiation", (-8, 0.5)).status_code == 400


def test_update_to_division_by_zero_returns_400(client):
    _, headers = new_user(client)
    calc_id = create(client, headers, "division", (10, 5)).json()["id"]
    r = client.put(f"/calculations/{calc_id}", json={"inputs": [5, 0]}, headers=headers)
    assert r.status_code == 400


@pytest.mark.parametrize("method", ["get", "put", "delete"])
def test_invalid_uuid_returns_400(client, method):
    _, headers = new_user(client)
    kwargs = {"json": {"inputs": [1, 2]}} if method == "put" else {}
    r = getattr(client, method)("/calculations/not-a-uuid", headers=headers, **kwargs)
    assert r.status_code == 400


@pytest.mark.parametrize("method", ["get", "put", "delete"])
def test_unknown_id_returns_404(client, method):
    _, headers = new_user(client)
    kwargs = {"json": {"inputs": [1, 2]}} if method == "put" else {}
    r = getattr(client, method)(f"/calculations/{uuid4()}", headers=headers, **kwargs)
    assert r.status_code == 404