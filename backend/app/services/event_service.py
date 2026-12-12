from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.event import Event
from app.repositories.event_repository import (
    EventRepository,
)
from app.schemas.event import EventCreate


class DuplicateEventCodeError(Exception):
    pass


class EventService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = EventRepository(db)

    def create_event(
        self,
        data: EventCreate,
    ) -> Event:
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
