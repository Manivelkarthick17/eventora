from datetime import UTC, datetime, time

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.models.event import Event
from app.schemas.event import EventSearchFilters


class EventRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_code(self, event_code: str) -> Event | None:
        statement = select(Event).where(Event.event_code == event_code)
        return self.db.scalar(statement)

    def reserve_seats(
        self,
        event_id: int,
        tickets: int,
        now: datetime,
    ) -> Event | None:
        statement = (
            update(Event)
            .where(
                Event.id == event_id,
                Event.is_deleted.is_(False),
                Event.event_datetime > now,
                Event.available_seats >= tickets,
            )
            .values(available_seats=(Event.available_seats - tickets))
            .returning(Event)
        )

        return self.db.scalars(statement).one_or_none()

    def get_by_id(self, event_id: int) -> Event | None:
        statement = select(Event).where(
            Event.id == event_id,
            Event.is_deleted.is_(False),
        )
        return self.db.scalar(statement)

    def create(self, event: Event) -> Event:
        self.db.add(event)
        self.db.flush()
        return event

    def update(self, event: Event, values: dict) -> Event:
        for field, value in values.items():
            setattr(event, field, value)

        self.db.flush()
        return event

    def delete(self, event: Event) -> None:
        event.is_deleted = True
        self.db.flush()

    def list_upcoming(self) -> list[Event]:
        return self.search(EventSearchFilters())

    def restore_seats(
        self,
        event_id: int,
        tickets: int,
    ) -> Event | None:
        statement = (
            update(Event)
            .where(
                Event.id == event_id,
                Event.available_seats <= 2**63 - 1 - tickets,
            )
            .values(available_seats=Event.available_seats + tickets)
            .returning(Event)
        )

        return self.db.scalars(statement).one_or_none()

    def search(
        self,
        filters: EventSearchFilters,
    ) -> list[Event]:
        statement = select(Event).where(
            Event.is_deleted.is_(False),
            Event.event_datetime > datetime.now(UTC),
        )

        if filters.name:
            statement = statement.where(
                Event.name.icontains(
                    filters.name,
                    autoescape=True,
                )
            )

        if filters.venue:
            statement = statement.where(
                Event.venue.icontains(
                    filters.venue,
                    autoescape=True,
                )
            )

        if filters.category:
            statement = statement.where(
                func.lower(Event.category) == filters.category.lower()
            )

        if filters.date_from is not None:
            start = datetime.combine(
                filters.date_from,
                time.min,
                tzinfo=UTC,
            )

            statement = statement.where(Event.event_datetime >= start)

        if filters.date_to is not None:
            end = datetime.combine(
                filters.date_to,
                time.max,
                tzinfo=UTC,
            )

            statement = statement.where(Event.event_datetime <= end)

        if filters.min_price is not None:
            statement = statement.where(Event.ticket_price >= filters.min_price)

        if filters.max_price is not None:
            statement = statement.where(Event.ticket_price <= filters.max_price)

        statement = statement.order_by(
            Event.event_datetime,
            Event.id,
        )

        return list(self.db.scalars(statement).all())

    def add_seats(
        self,
        event_id: int,
        seats: int,
    ) -> Event | None:
        statement = (
            update(Event)
            .where(
                Event.id == event_id,
                Event.is_deleted.is_(False),
                Event.available_seats <= 2**63 - 1 - seats,
            )
            .values(available_seats=Event.available_seats + seats)
            .returning(Event)
        )

        return self.db.scalars(statement).one_or_none()
