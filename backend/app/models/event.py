from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Event(Base):
    __tablename__ = "events"

    __table_args__ = (
        CheckConstraint(
            "ticket_price >= 0",
            name="ck_events_ticket_price",
        ),
        CheckConstraint(
            "available_seats >= 0",
            name="ck_events_available_seats",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    event_code: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        index=True,
    )

    name: Mapped[str] = mapped_column(String(150))

    venue: Mapped[str] = mapped_column(String(200))

    category: Mapped[str] = mapped_column(String(100))

    event_datetime: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        index=True,
    )

    ticket_price: Mapped[int] = mapped_column(Integer)

    available_seats: Mapped[int] = mapped_column(Integer)

    is_deleted: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
    )
