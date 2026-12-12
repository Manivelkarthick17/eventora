from typing import Literal

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest


class DuplicateEmailError(Exception):
    pass


class InvalidCredentialsError(Exception):
    pass


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = UserRepository(db)

    def register(self, data: RegisterRequest) -> User:
        return self._create_user(data, role="customer")

    def create_admin(self, data: RegisterRequest) -> User:
        return self._create_user(data, role="admin")

    def _create_user(
        self,
        data: RegisterRequest,
        role: Literal["customer", "admin"],
    ) -> User:
        existing_user = self.repository.get_by_email(data.email)

        if existing_user is not None:
            raise DuplicateEmailError("Email is already registered")

        user = User(
            name=data.name,
            email=data.email,
            password_hash=hash_password(data.password),
            role=role,
        )

        try:
            self.repository.create(user)
            self.db.commit()

        except IntegrityError as exc:
            self.db.rollback()

            if self.repository.get_by_email(data.email):
                raise DuplicateEmailError("Email is already registered") from exc

            raise

        return user

    def authenticate(self, data: LoginRequest) -> User:
        user = self.repository.get_by_email(data.email)

        if user is None:
            raise InvalidCredentialsError("Invalid email or password")

        if not verify_password(
            data.password,
            user.password_hash,
        ):
            raise InvalidCredentialsError("Invalid email or password")

        return user
