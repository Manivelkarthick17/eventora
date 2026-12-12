from sqlalchemy.orm import Session

from app.models.booking import Booking


class BookingRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        booking: Booking,
    ) -> Booking:
        self.db.add(booking)
        self.db.flush()

        return booking
