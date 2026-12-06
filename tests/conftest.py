import os

# Must be set before the app is imported, because settings are read at import time.
os.environ.setdefault("SECRET_KEY", "test-secret-key-that-is-at-least-32-bytes-long")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from main import app


@pytest.fixture()
def client():
    # Fresh in-memory database for every test
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False)

    def override_get_db():
        with TestingSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


USER = {
    "full_name": "John Doe",
    "username": "johndoe",
    "email": "john@example.com",
    "profile_image": None,
    "password": "secret123",
}


def register_and_login(client, **overrides):
    data = {**USER, **overrides}
    client.post("/auth/register", json=data)
    res = client.post("/auth/login", json={"email": data["email"], "password": data["password"]})
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


@pytest.fixture()
def auth_headers(client):
    return register_and_login(client)
