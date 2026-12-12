from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.event import Event
from app.repositories.event_repository import EventRepository
from app.schemas.event import EventCreate, EventSearchFilters


class DuplicateEventCodeError(Exception):
    pass


class EventNotFoundError(Exception):
    pass


class InventoryLimitError(Exception):
    pass


class EventService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = EventRepository(db)

    def add_seats(
        self,
        event_id: int,
        seats: int,
    ) -> Event:
        try:
            event = self.repository.add_seats(
                event_id,
                seats,
            )

            if event is None:
                self.get_event(event_id)

                raise InventoryLimitError("Seat inventory limit exceeded")

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

        return event

    def create_event(self, data: EventCreate) -> Event:
        existing_event = self.repository.get_by_code(data.event_code)

        if existing_event is not None:
            raise DuplicateEventCodeError("Event code already exists")

        event = Event(**data.model_dump())

        try:
            self.repository.create(event)
            self.db.commit()

        except IntegrityError as exc:
            self.db.rollback()

            if self.repository.get_by_code(data.event_code) is not None:
                raise DuplicateEventCodeError("Event code already exists") from exc

            raise

        return event

    def get_event(self, event_id: int) -> Event:
        event = self.repository.get_by_id(event_id)

        if event is None:
            raise EventNotFoundError("Event not found")

        return event

    def list_events(self) -> list[Event]:
        return self.repository.list_upcoming()

    def search_events(
        self,
        filters: EventSearchFilters,
    ) -> list[Event]:
        return self.repository.search(filters)

    def update_event(
        self,
        event_id: int,
        data: EventCreate,
    ) -> Event:
        event = self.get_event(event_id)

        existing_event = self.repository.get_by_code(data.event_code)

        if existing_event is not None and existing_event.id != event_id:
            raise DuplicateEventCodeError("Event code already exists")

        try:
            self.repository.update(
                event,
                data.model_dump(),
            )
            self.db.commit()

        except IntegrityError as exc:
            self.db.rollback()

            existing_event = self.repository.get_by_code(data.event_code)

            if existing_event is not None and existing_event.id != event_id:
                raise DuplicateEventCodeError("Event code already exists") from exc

            raise

        return event

    def delete_event(self, event_id: int) -> None:
        event = self.get_event(event_id)

        try:
            self.repository.delete(event)
            self.db.commit()

        except Exception:
            self.db.rollback()
            raise
