from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session, joinedload

from app.models.booking import Booking
from app.models.event import Event


class BookingRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, booking: Booking) -> Booking:
        self.db.add(booking)
        self.db.flush()
        return booking

    def list_by_user(self, user_id: int) -> list[Booking]:
        statement = (
            select(Booking)
            .options(joinedload(Booking.event))
            .where(Booking.user_id == user_id)
            .order_by(
                Booking.booked_at.desc(),
                Booking.id.desc(),
            )
        )

        return list(self.db.scalars(statement).all())

    def get_by_id(self, booking_id: int) -> Booking | None:
        statement = (
            select(Booking)
            .options(joinedload(Booking.event))
            .where(Booking.id == booking_id)
        )

        return self.db.scalar(statement)

    def cancel_confirmed(
        self,
        booking_id: int,
        user_id: int,
        now: datetime,
    ) -> Booking | None:
        statement = (
            update(Booking)
            .where(
                Booking.id == booking_id,
                Booking.user_id == user_id,
                Booking.status == "confirmed",
                Booking.event_id.in_(
                    select(Event.id).where(Event.event_datetime > now)
                ),
            )
            .values(status="cancelled")
            .returning(Booking)
        )

        return self.db.scalars(statement).one_or_none()
