from datetime import UTC, datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.event import Event


class Booking(Base):
    __tablename__ = "bookings"

    __table_args__ = (
        CheckConstraint(
            "ticket_count > 0",
            name="ck_bookings_ticket_count",
        ),
        CheckConstraint(
            "total_price >= 0",
            name="ck_bookings_total_price",
        ),
        CheckConstraint(
            "status IN ('confirmed', 'cancelled')",
            name="ck_bookings_status",
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        index=True,
    )

    event_id: Mapped[int] = mapped_column(
        ForeignKey("events.id"),
        index=True,
    )

    ticket_count: Mapped[int] = mapped_column(
        Integer,
    )

    total_price: Mapped[int] = mapped_column(
        Integer,
    )

    booked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="confirmed",
    )
    event: Mapped[Event] = relationship()
