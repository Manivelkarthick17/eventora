from fastapi import (
    APIRouter,
    HTTPException,
    status,
)

from app.api.dependencies import (
    AdminUser,
    DatabaseSession,
)
from app.schemas.event import (
    EventCreate,
    EventResponse,
)
from app.services.event_service import (
    DuplicateEventCodeError,
    EventService,
)

router = APIRouter(
    prefix="/api/events",
    tags=["Events"],
)


@router.post(
    "",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_event(
    data: EventCreate,
    db: DatabaseSession,
    admin: AdminUser,
):
    service = EventService(db)

    try:
        return service.create_event(data)

    except DuplicateEventCodeError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
