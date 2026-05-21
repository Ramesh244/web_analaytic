import pytest

@pytest.mark.asyncio
async def test_register_and_login(client):
    resp = await client.post("/auth/register", json={
        "email": "test@example.com", "password": "secret123", "org_name": "Test Org"
    })
    assert resp.status_code == 200
    assert "access_token" in resp.json()

    resp2 = await client.post("/auth/login", json={"email": "test@example.com", "password": "secret123"})
    assert resp2.status_code == 200

@pytest.mark.asyncio
async def test_login_wrong_password(client):
    await client.post("/auth/register", json={"email": "a@b.com", "password": "pass", "org_name": "Org"})
    resp = await client.post("/auth/login", json={"email": "a@b.com", "password": "wrong"})
    assert resp.status_code == 401