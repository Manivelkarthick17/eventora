from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository
from app.services.event_service import EventNotFoundError


class InsufficientSeatsError(Exception):
    pass


class EventAlreadyStartedError(Exception):
    pass


class BookingPriceLimitError(Exception):
    pass


class BookingNotFoundError(Exception):
    pass


class BookingOwnershipError(Exception):
    pass


class BookingAlreadyCancelledError(Exception):
    pass


class SeatRestorationError(Exception):
    pass


class BookingService:
    def __init__(self, db: Session):
        self.db = db
        self.event_repository = EventRepository(db)
        self.booking_repository = BookingRepository(db)

    def book_tickets(
        self,
        event_id: int,
        user_id: int,
        tickets: int,
    ) -> Booking:
        now = datetime.now(UTC)

        try:
            event = self.event_repository.reserve_seats(
                event_id=event_id,
                tickets=tickets,
                now=now,
            )

            if event is None:
                self._raise_reservation_error(event_id, now)

            total_price = event.ticket_price * tickets

            if total_price > 2**63 - 1:
                raise BookingPriceLimitError("Booking total exceeds supported limit")

            booking = Booking(
                user_id=user_id,
                event_id=event_id,
                ticket_count=tickets,
                total_price=total_price,
                booked_at=now,
                status="confirmed",
            )

            self.booking_repository.create(booking)

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

        return booking

    def _raise_reservation_error(
        self,
        event_id: int,
        now: datetime,
    ) -> None:
        event = self.event_repository.get_by_id(event_id)

        if event is None:
            raise EventNotFoundError("Event not found")

        event_datetime = event.event_datetime

        if event_datetime.tzinfo is None:
            event_datetime = event_datetime.replace(tzinfo=UTC)

        if event_datetime <= now:
            raise EventAlreadyStartedError("Event has already started")

        raise InsufficientSeatsError("Insufficient available seats")

    def list_my_bookings(
        self,
        user_id: int,
    ) -> list[Booking]:
        return self.booking_repository.list_by_user(user_id)

    def cancel_booking(
        self,
        booking_id: int,
        user_id: int,
    ) -> Booking:
        now = datetime.now(UTC)

        try:
            booking = self.booking_repository.cancel_confirmed(
                booking_id=booking_id,
                user_id=user_id,
                now=now,
            )

            if booking is None:
                self._raise_cancellation_error(
                    booking_id,
                    user_id,
                    now,
                )

            event = self.event_repository.restore_seats(
                event_id=booking.event_id,
                tickets=booking.ticket_count,
            )

            if event is None:
                raise SeatRestorationError("Unable to restore reserved seats")

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

        return booking

    def _raise_cancellation_error(
        self,
        booking_id: int,
        user_id: int,
        now: datetime,
    ) -> None:
        booking = self.booking_repository.get_by_id(booking_id)

        if booking is None:
            raise BookingNotFoundError("Booking not found")

        if booking.user_id != user_id:
            raise BookingOwnershipError("You can only cancel your own bookings")

        if booking.status == "cancelled":
            raise BookingAlreadyCancelledError("Booking has already been cancelled")

        event_datetime = booking.event.event_datetime

        if event_datetime.tzinfo is None:
            event_datetime = event_datetime.replace(tzinfo=UTC)

        if event_datetime <= now:
            raise EventAlreadyStartedError("Event has already started")

        raise SeatRestorationError("Booking could not be cancelled")
