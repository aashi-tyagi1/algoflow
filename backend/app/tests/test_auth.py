import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_root_and_health(client: AsyncClient):
    r = await client.get("/")
    assert r.status_code == 200
    assert r.json()["name"] == "AlgoFlow API"

    h = await client.get("/health")
    assert h.status_code == 200
    assert "version" in h.json()


@pytest.mark.asyncio
async def test_register_login_me_flow(client: AsyncClient):
    reg = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "alice@example.com",
            "username": "alice_dev",
            "password": "strongpassword1",
            "full_name": "Alice",
        },
    )
    assert reg.status_code == 201
    data = reg.json()
    assert data["email"] == "alice@example.com"
    assert data["access_token"]

    # Duplicate fails
    dup = await client.post(
        "/api/v1/auth/register",
        json={"email": "alice@example.com", "username": "alice2", "password": "strongpassword1"},
    )
    assert dup.status_code == 400

    # Login
    login = await client.post(
        "/api/v1/auth/login",
        json={"email": "alice@example.com", "password": "strongpassword1"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]

    # /me
    me = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["username"] == "alice_dev"

    # PATCH /me
    patch = await client.patch(
        "/api/v1/auth/me",
        json={"full_name": "Alice Smith"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert patch.status_code == 200
    assert patch.json()["full_name"] == "Alice Smith"


@pytest.mark.asyncio
async def test_invalid_login(client: AsyncClient):
    res = await client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@example.com", "password": "wrongpassword"},
    )
    assert res.status_code == 401
