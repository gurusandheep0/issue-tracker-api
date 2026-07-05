import os

os.environ["DATABASE_URL"] = "sqlite:///./test_issues.db"

import pytest
from httpx import ASGITransport, AsyncClient

from app.database import Base, engine
from app.main import app


@pytest.fixture(autouse=True)
def clean_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as test_client:
        yield test_client


@pytest.fixture
async def auth_headers(client):
    await client.post("/api/v1/auth/register", json={
        "name": "Intern Developer", "email": "intern@example.com", "password": "StrongPass123"
    })
    token = (await client.post("/api/v1/auth/login", json={
        "email": "intern@example.com", "password": "StrongPass123"
    })).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def anyio_backend():
    return "asyncio"
