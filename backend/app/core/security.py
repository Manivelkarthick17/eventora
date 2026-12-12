from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

from app.core.config import Settings

password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(
    password: str,
    hashed_password: str,
) -> bool:
    return password_hasher.verify(
        password,
        hashed_password,
    )


def create_access_token(
    user_id: int,
    settings: Settings,
) -> str:
    issued_at = datetime.now(UTC)

    expires_at = issued_at + timedelta(minutes=settings.access_token_expire_minutes)

    payload = {
        "sub": str(user_id),
        "iat": issued_at,
        "exp": expires_at,
    }

    return jwt.encode(
        payload,
        settings.jwt_secret_key.get_secret_value(),
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(
    token: str,
    settings: Settings,
) -> int:
    payload = jwt.decode(
        token,
        settings.jwt_secret_key.get_secret_value(),
        algorithms=[settings.jwt_algorithm],
        options={
            "require": ["sub", "iat", "exp"],
        },
    )

    subject = payload["sub"]

    if not isinstance(subject, str):
        raise jwt.InvalidTokenError("Invalid token subject")

    try:
        user_id = int(subject)
    except ValueError as exc:
        raise jwt.InvalidTokenError("Invalid token subject") from exc

    if user_id <= 0 or user_id > 2**63 - 1:
        raise jwt.InvalidTokenError("Invalid user ID")

    return user_id
