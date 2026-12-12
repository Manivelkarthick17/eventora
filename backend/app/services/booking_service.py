from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.repositories.booking_repository import (
    BookingRepository,
)
from app.repositories.event_repository import (
    EventRepository,
)
from app.services.event_service import EventNotFoundError


class InsufficientSeatsError(Exception):
    pass


class EventAlreadyStartedError(Exception):
    pass


class BookingPriceLimitError(Exception):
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
                self._raise_reservation_error(
                    event_id,
                    now,
                )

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
