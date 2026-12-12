import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def user_payload():
    return {
        "name": "Test User",
        "email": "user@example.com",
        "password": "SecurePass123",
    }


def test_register_user_successfully(client, user_payload):
    response = client.post(
        "/api/auth/register",
        json=user_payload,
    )

    assert response.status_code == 201

    data = response.json()

    assert isinstance(data["id"], int)
    assert data["name"] == user_payload["name"]
    assert data["email"] == user_payload["email"]
    assert data["role"] == "customer"
    assert "password" not in data
    assert "password_hash" not in data


def test_register_duplicate_email(client, user_payload):
    first_response = client.post(
        "/api/auth/register",
        json=user_payload,
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/api/auth/register",
        json=user_payload,
    )

    assert second_response.status_code == 409


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("name", ""),
        ("name", "   "),
        ("email", "invalid-email"),
        ("password", "123"),
        ("password", ""),
    ],
)
def test_register_rejects_invalid_input(client, user_payload, field, value):
    user_payload[field] = value

    response = client.post(
        "/api/auth/register",
        json=user_payload,
    )

    assert response.status_code == 422


def test_registration_cannot_grant_admin_role(client, user_payload):
    user_payload["role"] = "admin"

    response = client.post(
        "/api/auth/register",
        json=user_payload,
    )

    assert response.status_code == 201
    assert response.json()["role"] == "customer"
