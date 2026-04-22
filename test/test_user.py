from test_tweets import get_headers
import pytest

@pytest.mark.asyncio
async def test_get_current_user(client):
    response = await client.get("/api/users/me", headers={"api-key": "test"})
    assert response.status_code == 200

    data = response.json()
    assert data["result"] is True
    assert "user" in data
    assert "id" in data["user"]


@pytest.mark.asyncio
async def test_get_user_profile(client):
    response = await client.get("/api/users/2", headers={"api-key": "test1"})
    assert response.status_code == 200

    data = response.json()
    assert data["result"] is True
    assert "user" in data
    assert "tweets" in data


@pytest.mark.asyncio
async def test_follow_only_once(client):
    res1 = await client.post(
        "/api/users/1/follow",
        headers=get_headers("test")
    )


@pytest.mark.asyncio
async def test_unfollow(client):
    await client.post(
        "/api/users/2/unfollow",
        headers=get_headers("test1")
    )