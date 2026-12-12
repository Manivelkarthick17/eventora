import pytest
from pydantic import ValidationError

from app.core.config import Settings

TEST_SECRET = "a" * 64


def test_settings_load_valid_configuration():
    settings = Settings(
        _env_file=None,
        app_name="Eventora",
        database_url="sqlite:///:memory:",
        jwt_secret_key=TEST_SECRET,
        jwt_algorithm="HS256",
        access_token_expire_minutes=60,
    )

    assert settings.app_name == "Eventora"
    assert settings.database_url == "sqlite:///:memory:"
    assert settings.jwt_secret_key.get_secret_value() == TEST_SECRET
    assert settings.jwt_algorithm == "HS256"
    assert settings.access_token_expire_minutes == 60


@pytest.mark.parametrize(
    "secret",
    ["", "short-key", "replace-with-generated-secret"],
)
def test_settings_reject_weak_secret(secret):
    with pytest.raises(ValidationError) as exc:
        Settings(
            _env_file=None,
            jwt_secret_key=secret,
        )

    error = exc.value.errors()[0]
    assert error["loc"] == ("jwt_secret_key",)
    assert error["type"] == "value_error"


@pytest.mark.parametrize("minutes", [0, -10])
def test_settings_reject_invalid_token_expiry(minutes):
    with pytest.raises(ValidationError) as exc:
        Settings(
            _env_file=None,
            jwt_secret_key=TEST_SECRET,
            access_token_expire_minutes=minutes,
        )

    error = exc.value.errors()[0]
    assert error["loc"] == ("access_token_expire_minutes",)
    assert error["type"] == "greater_than"


def test_settings_reject_unsupported_jwt_algorithm():
    with pytest.raises(ValidationError) as exc:
        Settings(
            _env_file=None,
            jwt_secret_key=TEST_SECRET,
            jwt_algorithm="none",
        )

    error = exc.value.errors()[0]
    assert error["loc"] == ("jwt_algorithm",)
    assert error["type"] == "literal_error"
