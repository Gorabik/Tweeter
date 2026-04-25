from test_tweets import get_headers
import pytest

from unittest.mock import AsyncMock, MagicMock
from sqlalchemy.ext.asyncio import AsyncSession

from contextlib import asynccontextmanager
from sqlalchemy.ext.asyncio import AsyncSession

from routes.route import app, lifespan
from models.models import User


@pytest.mark.asyncio
async def test_lifespan_creates_users(monkeypatch):
    mock_conn = AsyncMock()
    mock_conn.run_sync = AsyncMock()

    mock_engine = MagicMock()
    mock_engine.begin.return_value.__aenter__.return_value = mock_conn

    mock_session = AsyncMock(spec=AsyncSession)


    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = None

    mock_session.execute = AsyncMock(return_value=mock_result)

    @asynccontextmanager
    async def fake_session():
        yield mock_session

    monkeypatch.setattr("routes.route.engine", mock_engine)
    monkeypatch.setattr("routes.route.async_session", fake_session)

    async with lifespan(app):
        pass

    assert mock_session.add.called
    assert mock_session.commit.called


@pytest.mark.asyncio
async def test_get_current_user(client):
    response = await client.get("/api/users/me", headers={"api-key": "test1"})
    assert response.status_code == 200

    data = response.json()
    assert data["result"] is True
    assert data["user"]["username"] is not None
    assert "id" in data["user"]


@pytest.mark.asyncio
async def test_follow_only_once(client):
    res1 = await client.post(
        "/api/users/1/follow",
        headers=get_headers("test")
    )
    assert res1.status_code == 200
    assert res1.json()["is_following"] is True


@pytest.mark.asyncio
async def test_invalid_api_key(client):
    response = await client.delete("/api/tweets/1", headers={"api-key": "wrong_key"})
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid API key"


@pytest.mark.asyncio
async def test_user_not_found(client):
    response = await client.get("/api/users/999999")
    assert response.status_code == 404

@pytest.mark.asyncio
async def test_home_page_returns_html(client):
    response = await client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]

@pytest.mark.asyncio
async def test_get_me(client):
    response = await client.get("/api/users/me", headers={"api-key": "test"})
    assert response.status_code == 200

    data = response.json()
    assert data["result"] is True
    assert data["user"]["username"] is not None
    assert "id" in data["user"]
    assert "followers" in data["user"]
    assert "following" in data["user"]
77-82, 121-123, 134-152, 165-172, 185-193, 209-215, 231-237, 250-259, 274, 295-309, 335-359, 372, 375-395, 398-415
77-82, 87, 121-123, 134-152, 165-172, 185-193, 209-215, 231-237, 250-259, 274, 295-309, 335-359, 372, 375-395, 398-415
@pytest.mark.asyncio
async def test_follow_twice(client):
    await client.post("/api/users/2/follow", headers={"api-key": "test"})
    response = await client.post("/api/users/2/follow", headers={"api-key": "test"})
    assert response.json()["is_following"] is True


@pytest.mark.asyncio
async def test_unfollow_not_following(client):
    response = await client.delete(
        "/api/users/2/follow",
        headers={"api-key": "test"}
    )
    
    assert response.json()["is_following"] is False


@pytest.mark.asyncio
async def test_user_profile_without_auth(client):
    response = await client.get("/api/users/1")
    
    data = response.json()
    assert data["result"] is True
    assert data["user"]["is_following"] is False


@pytest.mark.asyncio
async def test_user_profile_is_following(client):
    await client.post("/api/users/2/follow", headers={"api-key": "test"})
    response = await client.get("/api/users/2", headers={"api-key": "test"})
    assert response.json()["user"]["is_following"] is True

