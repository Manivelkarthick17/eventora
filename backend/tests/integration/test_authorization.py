from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
import pytest
from fastapi import Depends

from app.models.user import User


@pytest.fixture
def protected_client(client):
    from app.api.dependencies import (
        get_current_user,
        require_admin,
    )

    @client.app.get("/test/protected")
    def protected(
        user: Annotated[User, Depends(get_current_user)],
    ):
        return {"id": user.id, "role": user.role}

    @client.app.get("/test/admin")
    def admin_only(
        user: Annotated[User, Depends(require_admin)],
    ):
        return {"id": user.id, "role": user.role}

    return client


@pytest.fixture
def customer(protected_client):
    payload = {
        "name": "Test Customer",
        "email": "customer@example.com",
        "password": "SecurePass123",
    }

    response = protected_client.post(
        "/api/auth/register",
        json=payload,
    )

    assert response.status_code == 201

    user_id = response.json()["id"]

    response = protected_client.post(
        "/api/auth/login",
        json={
            "email": payload["email"],
            "password": payload["password"],
        },
    )

    assert response.status_code == 200

    return {
        "id": user_id,
        "token": response.json()["access_token"],
    }


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def test_protected_route_rejects_missing_token(
    protected_client,
):
    response = protected_client.get("/test/protected")

    assert response.status_code == 401


def test_protected_route_rejects_invalid_token(
    protected_client,
):
    response = protected_client.get(
        "/test/protected",
        headers=auth_headers("invalid-token"),
    )

    assert response.status_code == 401


def test_protected_route_accepts_valid_token(protected_client, customer):
    response = protected_client.get(
        "/test/protected",
        headers=auth_headers(customer["token"]),
    )

    assert response.status_code == 200
    assert response.json()["id"] == customer["id"]
    assert response.json()["role"] == "customer"


def test_protected_route_rejects_expired_token(
    protected_client, customer, test_settings
):
    now = datetime.now(UTC)

    token = jwt.encode(
        {
            "sub": str(customer["id"]),
            "iat": now - timedelta(hours=2),
            "exp": now - timedelta(hours=1),
        },
        test_settings.jwt_secret_key.get_secret_value(),
        algorithm=test_settings.jwt_algorithm,
    )

    response = protected_client.get(
        "/test/protected",
        headers=auth_headers(token),
    )

    assert response.status_code == 401


def test_protected_route_rejects_wrong_signature(
    protected_client, customer, test_settings
):
    now = datetime.now(UTC)

    token = jwt.encode(
        {
            "sub": str(customer["id"]),
            "iat": now,
            "exp": now + timedelta(hours=1),
        },
        "incorrect-secret-key-" * 4,
        algorithm=test_settings.jwt_algorithm,
    )

    response = protected_client.get(
        "/test/protected",
        headers=auth_headers(token),
    )

    assert response.status_code == 401


def test_protected_route_rejects_unknown_user(protected_client, test_settings):
    now = datetime.now(UTC)

    token = jwt.encode(
        {
            "sub": "999999",
            "iat": now,
            "exp": now + timedelta(hours=1),
        },
        test_settings.jwt_secret_key.get_secret_value(),
        algorithm=test_settings.jwt_algorithm,
    )

    response = protected_client.get(
        "/test/protected",
        headers=auth_headers(token),
    )

    assert response.status_code == 401


def test_customer_cannot_access_admin_route(protected_client, customer):
    response = protected_client.get(
        "/test/admin",
        headers=auth_headers(customer["token"]),
    )

    assert response.status_code == 403


def test_admin_can_access_admin_route(
    protected_client,
    customer,
    test_session_factory,
):
    with test_session_factory() as session:
        user = session.get(User, customer["id"])
        user.role = "admin"
        session.commit()

    response = protected_client.get(
        "/test/admin",
        headers=auth_headers(customer["token"]),
    )

    assert response.status_code == 200
    assert response.json()["role"] == "admin"


def test_admin_route_rejects_unauthenticated_user(
    protected_client,
):
    response = protected_client.get("/test/admin")

    assert response.status_code == 401
