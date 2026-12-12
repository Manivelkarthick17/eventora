import pytest
from sqlalchemy import select

from app.core.security import verify_password
from app.models.user import User
from app.schemas.auth import RegisterRequest
from app.services.auth_service import (
    AuthService,
    DuplicateEmailError,
)


@pytest.fixture
def admin_data():
    return RegisterRequest(
        name="Eventora Admin",
        email="admin@example.com",
        password="SecureAdmin123",
    )


def test_create_administrator(client, test_session_factory, admin_data):
    with test_session_factory() as session:
        service = AuthService(session)
        admin = service.create_admin(admin_data)

        assert admin.id is not None
        assert admin.role == "admin"
        assert admin.email == admin_data.email

    with test_session_factory() as session:
        stored_admin = session.scalar(
            select(User).where(User.email == admin_data.email)
        )

        assert stored_admin is not None
        assert stored_admin.role == "admin"


def test_admin_password_is_securely_hashed(client, test_session_factory, admin_data):
    with test_session_factory() as session:
        service = AuthService(session)
        admin = service.create_admin(admin_data)

        assert admin.password_hash != admin_data.password

        assert verify_password(
            admin_data.password,
            admin.password_hash,
        )


def test_duplicate_admin_email_is_rejected(client, test_session_factory, admin_data):
    with test_session_factory() as session:
        service = AuthService(session)
        service.create_admin(admin_data)

        with pytest.raises(DuplicateEmailError):
            service.create_admin(admin_data)


def test_existing_customer_is_not_promoted(client, test_session_factory, admin_data):
    response = client.post(
        "/api/auth/register",
        json=admin_data.model_dump(),
    )

    assert response.status_code == 201

    with test_session_factory() as session:
        service = AuthService(session)

        with pytest.raises(DuplicateEmailError):
            service.create_admin(admin_data)

        user = session.scalar(select(User).where(User.email == admin_data.email))

        assert user.role == "customer"


def test_administrator_can_login(client, test_session_factory, admin_data):
    with test_session_factory() as session:
        service = AuthService(session)
        service.create_admin(admin_data)

    response = client.post(
        "/api/auth/login",
        json={
            "email": admin_data.email,
            "password": admin_data.password,
        },
    )

    assert response.status_code == 200
    assert response.json()["user"]["role"] == "admin"
    assert response.json()["access_token"]
