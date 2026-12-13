from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from threading import Barrier

import pytest
from sqlalchemy import select

from app.db.base import Base
from app.db.session import (
    create_db_engine,
    create_session_factory,
)
from app.models.booking import Booking
from app.models.event import Event
from app.models.user import User
from app.services.booking_service import (
    BookingAlreadyCancelledError,
    BookingService,
    InsufficientSeatsError,
)


@pytest.fixture
def concurrent_database(tmp_path):
    database_path = tmp_path / "concurrency.db"

    engine = create_db_engine(f"sqlite:///{database_path.as_posix()}")

    Base.metadata.create_all(bind=engine)

    session_factory = create_session_factory(engine)

    with session_factory() as session:
        first_user = User(
            name="Customer A",
            email="customer-a@example.com",
            password_hash="unused-test-hash",
            role="customer",
        )

        second_user = User(
            name="Customer B",
            email="customer-b@example.com",
            password_hash="unused-test-hash",
            role="customer",
        )

        event = Event(
            event_code="CONCURRENT001",
            name="Concurrency Test Event",
            venue="Coimbatore",
            category="Technology",
            event_datetime=(datetime.now(UTC) + timedelta(days=30)),
            ticket_price=49900,
            available_seats=5,
        )

        session.add_all([first_user, second_user, event])

        session.commit()

        data = {
            "session_factory": session_factory,
            "event_id": event.id,
            "user_ids": [
                first_user.id,
                second_user.id,
            ],
        }

    try:
        yield data
    finally:
        engine.dispose()


def test_concurrent_booking_prevents_overbooking(
    concurrent_database,
):
    session_factory = concurrent_database["session_factory"]

    event_id = concurrent_database["event_id"]
    user_ids = concurrent_database["user_ids"]

    barrier = Barrier(2)

    def book(user_id):
        with session_factory() as session:
            service = BookingService(session)

            barrier.wait(timeout=10)

            try:
                service.book_tickets(
                    event_id=event_id,
                    user_id=user_id,
                    tickets=4,
                )

                return "success"

            except InsufficientSeatsError:
                return "insufficient_seats"

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(book, user_ids))

    assert results.count("success") == 1
    assert results.count("insufficient_seats") == 1

    with session_factory() as session:
        event = session.get(Event, event_id)

        bookings = list(session.scalars(select(Booking)).all())

        assert event.available_seats == 1
        assert len(bookings) == 1
        assert bookings[0].ticket_count == 4
        assert bookings[0].status == "confirmed"


def test_concurrent_valid_bookings_both_succeed(
    concurrent_database,
):
    session_factory = concurrent_database["session_factory"]

    event_id = concurrent_database["event_id"]
    user_ids = concurrent_database["user_ids"]

    barrier = Barrier(2)

    def book(user_id):
        with session_factory() as session:
            service = BookingService(session)

            barrier.wait(timeout=10)

            booking = service.book_tickets(
                event_id=event_id,
                user_id=user_id,
                tickets=2,
            )

            return booking.id

    with ThreadPoolExecutor(max_workers=2) as executor:
        booking_ids = list(executor.map(book, user_ids))

    assert len(set(booking_ids)) == 2

    with session_factory() as session:
        event = session.get(Event, event_id)

        bookings = list(session.scalars(select(Booking)).all())

        assert event.available_seats == 1
        assert len(bookings) == 2

        assert sum(booking.ticket_count for booking in bookings) == 4


def test_concurrent_cancellation_restores_seats_once(
    concurrent_database,
):
    session_factory = concurrent_database["session_factory"]

    event_id = concurrent_database["event_id"]
    user_id = concurrent_database["user_ids"][0]

    with session_factory() as session:
        booking = BookingService(session).book_tickets(
            event_id=event_id,
            user_id=user_id,
            tickets=4,
        )

        booking_id = booking.id

    barrier = Barrier(2)

    def cancel(_):
        with session_factory() as session:
            service = BookingService(session)

            barrier.wait(timeout=10)

            try:
                service.cancel_booking(
                    booking_id=booking_id,
                    user_id=user_id,
                )

                return "success"

            except BookingAlreadyCancelledError:
                return "already_cancelled"

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(cancel, range(2)))

    assert results.count("success") == 1
    assert results.count("already_cancelled") == 1

    with session_factory() as session:
        event = session.get(Event, event_id)
        booking = session.get(Booking, booking_id)

        assert event.available_seats == 5
        assert booking.status == "cancelled"
