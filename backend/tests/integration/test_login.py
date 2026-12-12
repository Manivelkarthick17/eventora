from datetime import UTC, datetime

import jwt
import pytest

from app.core.config import get_settings


@pytest.fixture
def registered_user(client):
    payload = {
        "name": "Login Test User",
        "email": "login@example.com",
        "password": "SecurePass123",
    }

    response = client.post(
        "/api/auth/register",
        json=payload,
    )

    assert response.status_code == 201

    return {
        **payload,
        "id": response.json()["id"],
    }


def test_login_successfully(client, registered_user):
    response = client.post(
        "/api/auth/login",
        json={
            "email": registered_user["email"],
            "password": registered_user["password"],
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data["access_token"], str)
    assert data["access_token"]
    assert data["token_type"] == "bearer"

    assert data["user"]["id"] == registered_user["id"]
    assert data["user"]["name"] == registered_user["name"]
    assert data["user"]["email"] == registered_user["email"]
    assert data["user"]["role"] == "customer"

    assert "password" not in data
    assert "password_hash" not in data
    assert "password" not in data["user"]
    assert "password_hash" not in data["user"]


def test_login_rejects_incorrect_password(client, registered_user):
    response = client.post(
        "/api/auth/login",
        json={
            "email": registered_user["email"],
            "password": "WrongPassword123",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == ("Invalid email or password")


def test_login_rejects_unknown_email(client):
    response = client.post(
        "/api/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "SecurePass123",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == ("Invalid email or password")


def test_login_accepts_case_insensitive_email(client, registered_user):
    response = client.post(
        "/api/auth/login",
        json={
            "email": registered_user["email"].upper(),
            "password": registered_user["password"],
        },
    )

    assert response.status_code == 200


@pytest.mark.parametrize(
    "payload",
    [
        {
            "email": "invalid-email",
            "password": "SecurePass123",
        },
        {
            "email": "login@example.com",
            "password": "",
        },
        {
            "email": "login@example.com",
        },
    ],
)
def test_login_rejects_invalid_input(client, payload):
    response = client.post(
        "/api/auth/login",
        json=payload,
    )

    assert response.status_code == 422


def test_login_returns_valid_signed_jwt(client, registered_user):
    response = client.post(
        "/api/auth/login",
        json={
            "email": registered_user["email"],
            "password": registered_user["password"],
        },
    )

    assert response.status_code == 200

    token = response.json()["access_token"]
    settings = get_settings()

    claims = jwt.decode(
        token,
        settings.jwt_secret_key.get_secret_value(),
        algorithms=[settings.jwt_algorithm],
        options={
            "require": ["sub", "iat", "exp"],
        },
    )

    assert claims["sub"] == str(registered_user["id"])

    assert claims["exp"] > datetime.now(UTC).timestamp()

    assert claims["exp"] - claims["iat"] == (settings.access_token_expire_minutes * 60)

    assert "password" not in claims
    assert "password_hash" not in claims
