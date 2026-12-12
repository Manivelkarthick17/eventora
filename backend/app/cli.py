from collections.abc import Callable
from getpass import getpass

from pydantic import ValidationError

from app.db.base import Base
from app.db.session import get_engine, get_session_factory
from app.schemas.auth import RegisterRequest
from app.services.auth_service import (
    AuthService,
    DuplicateEmailError,
)


def collect_admin_details(
    read_input: Callable[[str], str] = input,
    read_password: Callable[[str], str] = getpass,
) -> RegisterRequest:
    name = read_input("Administrator name: ")
    email = read_input("Administrator email: ")

    password = read_password("Password: ")
    confirmation = read_password("Confirm password: ")

    if password != confirmation:
        raise ValueError("Passwords do not match")

    return RegisterRequest(
        name=name,
        email=email,
        password=password,
    )


def main() -> int:
    print("Eventora Administrator Setup")
    print("----------------------------")

    try:
        data = collect_admin_details()

        Base.metadata.create_all(bind=get_engine())

        with get_session_factory()() as session:
            service = AuthService(session)
            admin = service.create_admin(data)

            print("Administrator created successfully.")
            print(f"Administrator ID: {admin.id}")
            print(f"Email: {admin.email}")

        return 0

    except ValidationError:
        print("Invalid administrator details.")
        return 1

    except (DuplicateEmailError, ValueError) as exc:
        print(f"Error: {exc}")
        return 1

    except (KeyboardInterrupt, EOFError):
        print("\nAdministrator setup cancelled.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
