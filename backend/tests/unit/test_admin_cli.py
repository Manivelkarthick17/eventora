from app.cli import collect_admin_details


def test_collect_admin_details():
    answers = iter(
        [
            "Eventora Admin",
            "admin@example.com",
        ]
    )

    passwords = iter(
        [
            "SecureAdmin123",
            "SecureAdmin123",
        ]
    )

    result = collect_admin_details(
        read_input=lambda _: next(answers),
        read_password=lambda _: next(passwords),
    )

    assert result.name == "Eventora Admin"
    assert result.email == "admin@example.com"
    assert result.password == "SecureAdmin123"


def test_reject_mismatched_passwords():
    import pytest

    answers = iter(
        [
            "Eventora Admin",
            "admin@example.com",
        ]
    )

    passwords = iter(
        [
            "SecureAdmin123",
            "DifferentPassword123",
        ]
    )

    with pytest.raises(
        ValueError,
        match="Passwords do not match",
    ):
        collect_admin_details(
            read_input=lambda _: next(answers),
            read_password=lambda _: next(passwords),
        )
