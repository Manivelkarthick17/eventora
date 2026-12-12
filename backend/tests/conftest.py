import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings, get_settings
from app.db.session import (
    create_db_engine,
    create_session_factory,
    get_db,
)
from app.main import create_app
from app.schemas.auth import RegisterRequest
from app.services.auth_service import AuthService


@pytest.fixture
def test_settings():
    return Settings(
        _env_file=None,
        app_name="Eventora Test",
        database_url="sqlite:///:memory:",
        jwt_secret_key="test-secret-key-" * 4,
        jwt_algorithm="HS256",
        access_token_expire_minutes=60,
    )


@pytest.fixture
def test_engine():
    engine = create_db_engine("sqlite:///:memory:")

    try:
        yield engine

    finally:
        engine.dispose()


@pytest.fixture
def test_session_factory(test_engine):
    return create_session_factory(test_engine)


@pytest.fixture
def client(
    test_engine,
    test_session_factory,
    test_settings,
):
    application = create_app(database_engine=test_engine)

    def override_get_db():
        with test_session_factory() as session:
            yield session

    def override_get_settings():
        return test_settings

    application.dependency_overrides[get_db] = override_get_db

    application.dependency_overrides[get_settings] = override_get_settings

    try:
        with TestClient(application) as test_client:
            yield test_client

    finally:
        application.dependency_overrides.clear()


@pytest.fixture
def admin_headers(client, test_session_factory):
    data = RegisterRequest(
        name="Test Administrator",
        email="admin@example.com",
        password="SecureAdmin123",
    )

    with test_session_factory() as session:
        AuthService(session).create_admin(data)

    response = client.post(
        "/api/auth/login",
        json={
            "email": data.email,
            "password": data.password,
        },
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def customer_headers(client):
    payload = {
        "name": "Test Customer",
        "email": "customer@example.com",
        "password": "SecurePass123",
    }

    response = client.post(
        "/api/auth/register",
        json=payload,
    )

    assert response.status_code == 201

    response = client.post(
        "/api/auth/login",
        json={
            "email": payload["email"],
            "password": payload["password"],
        },
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}
