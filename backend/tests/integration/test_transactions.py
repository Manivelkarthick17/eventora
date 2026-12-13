from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import select

from app.models.booking import Booking
from app.models.event import Event
from app.models.user import User
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository
from app.services.booking_service import (
    BookingPriceLimitError,
    BookingService,
    SeatRestorationError,
)


@pytest.fixture
def transaction_data(client, test_session_factory):
    with test_session_factory() as session:
        user = User(
            name="Transaction Customer",
            email="transaction@example.com",
            password_hash="unused-test-hash",
            role="customer",
        )

        event = Event(
            event_code="TRANSACTION001",
            name="Transaction Test Event",
            venue="Coimbatore",
            category="Technology",
            event_datetime=(datetime.now(UTC) + timedelta(days=30)),
            ticket_price=49900,
            available_seats=10,
        )

        session.add_all([user, event])
        session.commit()

        return {
            "user_id": user.id,
            "event_id": event.id,
        }


def test_booking_creation_failure_restores_inventory(
    transaction_data,
    test_session_factory,
    monkeypatch,
):
    event_id = transaction_data["event_id"]
    user_id = transaction_data["user_id"]

    def fail_create(self, booking):
        raise RuntimeError("Simulated booking creation failure")

    monkeypatch.setattr(
        BookingRepository,
        "create",
        fail_create,
    )

    with test_session_factory() as session:
        service = BookingService(session)

        with pytest.raises(
            RuntimeError,
            match="Simulated booking creation failure",
        ):
            service.book_tickets(
                event_id=event_id,
                user_id=user_id,
                tickets=2,
            )

    with test_session_factory() as session:
        event = session.get(Event, event_id)

        bookings = list(session.scalars(select(Booking)).all())

        assert event.available_seats == 10
        assert bookings == []


def test_cancellation_failure_preserves_booking(
    transaction_data,
    test_session_factory,
    monkeypatch,
):
    event_id = transaction_data["event_id"]
    user_id = transaction_data["user_id"]

    with test_session_factory() as session:
        booking = BookingService(session).book_tickets(
            event_id=event_id,
            user_id=user_id,
            tickets=2,
        )

        booking_id = booking.id

    def fail_restore(self, event_id, tickets):
        raise RuntimeError("Simulated seat restoration failure")

    monkeypatch.setattr(
        EventRepository,
        "restore_seats",
        fail_restore,
    )

    with test_session_factory() as session:
        service = BookingService(session)

        with pytest.raises(
            RuntimeError,
            match="Simulated seat restoration failure",
        ):
            service.cancel_booking(
                booking_id=booking_id,
                user_id=user_id,
            )

    with test_session_factory() as session:
        event = session.get(Event, event_id)
        booking = session.get(Booking, booking_id)

        assert event.available_seats == 8
        assert booking.status == "confirmed"


def test_booking_price_overflow_rolls_back_inventory(
    transaction_data,
    test_session_factory,
):
    event_id = transaction_data["event_id"]
    user_id = transaction_data["user_id"]

    with test_session_factory() as session:
        event = session.get(Event, event_id)

        event.ticket_price = 2**63 - 1

        session.commit()

    with test_session_factory() as session:
        service = BookingService(session)

        with pytest.raises(BookingPriceLimitError):
            service.book_tickets(
                event_id=event_id,
                user_id=user_id,
                tickets=2,
            )

    with test_session_factory() as session:
        event = session.get(Event, event_id)

        bookings = list(session.scalars(select(Booking)).all())

        assert event.available_seats == 10
        assert bookings == []


def test_seat_restoration_overflow_preserves_booking(
    transaction_data,
    test_session_factory,
):
    event_id = transaction_data["event_id"]
    user_id = transaction_data["user_id"]

    with test_session_factory() as session:
        booking = BookingService(session).book_tickets(
            event_id=event_id,
            user_id=user_id,
            tickets=2,
        )

        booking_id = booking.id

        event = session.get(Event, event_id)

        event.available_seats = 2**63 - 1

        session.commit()

    with test_session_factory() as session:
        service = BookingService(session)

        with pytest.raises(SeatRestorationError):
            service.cancel_booking(
                booking_id=booking_id,
                user_id=user_id,
            )

    with test_session_factory() as session:
        event = session.get(Event, event_id)
        booking = session.get(Booking, booking_id)

        assert event.available_seats == 2**63 - 1
        assert booking.status == "confirmed"


def test_booking_failure_after_insert_rolls_back_all_changes(
    transaction_data,
    test_session_factory,
    monkeypatch,
):
    event_id = transaction_data["event_id"]
    user_id = transaction_data["user_id"]

    original_create = BookingRepository.create

    def fail_after_insert(self, booking):
        original_create(self, booking)

        raise RuntimeError("Simulated failure after insert")

    monkeypatch.setattr(
        BookingRepository,
        "create",
        fail_after_insert,
    )

    with test_session_factory() as session:
        service = BookingService(session)

        with pytest.raises(
            RuntimeError,
            match="Simulated failure after insert",
        ):
            service.book_tickets(
                event_id=event_id,
                user_id=user_id,
                tickets=2,
            )

    with test_session_factory() as session:
        event = session.get(Event, event_id)

        bookings = list(session.scalars(select(Booking)).all())

        assert event.available_seats == 10
        assert bookings == []


def test_cancellation_failure_after_restoration_rolls_back(
    transaction_data,
    test_session_factory,
    monkeypatch,
):
    event_id = transaction_data["event_id"]
    user_id = transaction_data["user_id"]

    with test_session_factory() as session:
        booking = BookingService(session).book_tickets(
            event_id=event_id,
            user_id=user_id,
            tickets=2,
        )

        booking_id = booking.id

    original_restore = EventRepository.restore_seats

    def fail_after_restore(self, event_id, tickets):
        original_restore(self, event_id, tickets)

        raise RuntimeError("Simulated failure after restoration")

    monkeypatch.setattr(
        EventRepository,
        "restore_seats",
        fail_after_restore,
    )

    with test_session_factory() as session:
        service = BookingService(session)

        with pytest.raises(
            RuntimeError,
            match="Simulated failure after restoration",
        ):
            service.cancel_booking(
                booking_id=booking_id,
                user_id=user_id,
            )

    with test_session_factory() as session:
        event = session.get(Event, event_id)
        booking = session.get(Booking, booking_id)

        assert event.available_seats == 8
        assert booking.status == "confirmed"
