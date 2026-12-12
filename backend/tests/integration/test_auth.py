import pytest

from sqlalchemy import select

from app.core.security import verify_password
from app.models.user import User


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


def test_registered_password_is_securely_hashed(
    client, user_payload, test_session_factory
):
    response = client.post(
        "/api/auth/register",
        json=user_payload,
    )

    assert response.status_code == 201

    with test_session_factory() as session:
        user = session.scalar(select(User).where(User.email == user_payload["email"]))

        assert user is not None
        assert user.password_hash != user_payload["password"]
        assert user.password_hash.startswith("$argon2id$")

        assert verify_password(
            user_payload["password"],
            user.password_hash,
        )

        assert not verify_password(
            "IncorrectPassword123",
            user.password_hash,
        )


def test_registration_rejects_case_insensitive_duplicate(client, user_payload):
    first_response = client.post(
        "/api/auth/register",
        json=user_payload,
    )

    assert first_response.status_code == 201

    user_payload["email"] = user_payload["email"].upper()

    second_response = client.post(
        "/api/auth/register",
        json=user_payload,
    )

    assert second_response.status_code == 409


def test_registered_user_is_stored_in_database(
    client, user_payload, test_session_factory
):
    response = client.post(
        "/api/auth/register",
        json=user_payload,
    )

    assert response.status_code == 201

    with test_session_factory() as session:
        user = session.get(
            User,
            response.json()["id"],
        )

        assert user is not None
        assert user.name == user_payload["name"]
        assert user.email == user_payload["email"]
        assert user.role == "customer"
        assert user.created_at is not None
