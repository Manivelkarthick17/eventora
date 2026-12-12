from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.event import Event


class EventRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_code(
        self,
        event_code: str,
    ) -> Event | None:
        statement = select(Event).where(Event.event_code == event_code)

        return self.db.scalar(statement)

    def create(self, event: Event) -> Event:
        self.db.add(event)
        self.db.flush()

        return event
