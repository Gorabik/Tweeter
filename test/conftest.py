import asyncio
import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import (create_async_engine,
                                    AsyncSession)
from sqlalchemy.orm import sessionmaker
from database.database import Base, get_db
from models.models import User
from routes.route import app
from httpx import (AsyncClient, ASGITransport)
import sys
import os

TEST_DATABASE_URL = "http://localhost:8001"
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

@pytest_asyncio.fixture(scope="session")
async def async_engine():
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    await engine.dispose()

@pytest.fixture
async def user(db_session):
    user = User(username="apiuser", api_key="usertest")
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user
    
@pytest_asyncio.fixture
async def db_session(async_engine):
    async_session = sessionmaker(
        async_engine,
        class_=AsyncSession,
        expire_on_commit=False
    )

    async with async_session() as session:
        session.add_all([
            User(username="user", api_key="test"),
            User(username="user1", api_key="test1"),
        ])
        await session.commit()

        yield session


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

    
@pytest_asyncio.fixture  
async def client(db_session): 
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://localhost:8001"
    ) as client:
        yield client
    
    app.dependency_overrides.clear()

@pytest.mark.asyncio
async def test_invalid_api_key_returns_401(client):
    response = await client.delete("/api/tweets/1", headers={"api-key": "wrong_key"})
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid API key"
    
@pytest.mark.asyncio
async def test_home_page_returns_html(client):
    response = await client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]

@pytest.mark.asyncio
async def test_favicon(client):
    response = await client.get("/favicon.ico")
    assert response.status_code in (200, 404)

@pytest.mark.asyncio
async def test_home_page(client):
    response = await client.get("/")
    assert response.status_code == 200

@pytest_asyncio.fixture(autouse=True)
async def clean_db(async_engine):
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)