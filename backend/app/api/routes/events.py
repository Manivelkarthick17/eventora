from typing import Annotated

from fastapi import (
    APIRouter,
    HTTPException,
    Path,
    Query,
    Response,
    status,
)

from app.api.dependencies import (
    AdminUser,
    CurrentUser,
    DatabaseSession,
)
from app.schemas.booking import (
    BookingRequest,
    BookingResponse,
)
from app.schemas.event import (
    AddSeatsRequest,
    EventCreate,
    EventResponse,
    EventSearchFilters,
)
from app.services.booking_service import (
    BookingPriceLimitError,
    BookingService,
    EventAlreadyStartedError,
    InsufficientSeatsError,
)
from app.services.event_service import (
    DuplicateEventCodeError,
    EventNotFoundError,
    EventService,
    InventoryLimitError,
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


@router.get(
    "",
    response_model=list[EventResponse],
)
def list_events(
    db: DatabaseSession,
    user: CurrentUser,
):
    service = EventService(db)
    return service.list_events()


@router.get(
    "/search",
    response_model=list[EventResponse],
)
def search_events(
    filters: Annotated[EventSearchFilters, Query()],
    db: DatabaseSession,
    user: CurrentUser,
):
    service = EventService(db)
    return service.search_events(filters)


@router.put(
    "/{event_id}",
    response_model=EventResponse,
)
def update_event(
    event_id: Annotated[int, Path(gt=0, le=2**63 - 1)],
    data: EventCreate,
    db: DatabaseSession,
    admin: AdminUser,
):
    service = EventService(db)

    try:
        return service.update_event(event_id, data)

    except EventNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    except DuplicateEventCodeError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
def delete_event(
    event_id: Annotated[int, Path(gt=0, le=2**63 - 1)],
    db: DatabaseSession,
    admin: AdminUser,
) -> Response:
    service = EventService(db)

    try:
        service.delete_event(event_id)

    except EventNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{event_id}/add-seats",
    response_model=EventResponse,
    status_code=status.HTTP_200_OK,
)
def add_seats(
    event_id: Annotated[int, Path(gt=0, le=2**63 - 1)],
    data: AddSeatsRequest,
    db: DatabaseSession,
    admin: AdminUser,
):
    service = EventService(db)

    try:
        return service.add_seats(
            event_id,
            data.seats,
        )

    except EventNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    except InventoryLimitError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


@router.post(
    "/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
)
def book_tickets(
    event_id: Annotated[int, Path(gt=0, le=2**63 - 1)],
    data: BookingRequest,
    db: DatabaseSession,
    user: CurrentUser,
):
    service = BookingService(db)

    try:
        return service.book_tickets(
            event_id=event_id,
            user_id=user.id,
            tickets=data.tickets,
        )

    except EventNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    except (
        InsufficientSeatsError,
        EventAlreadyStartedError,
        BookingPriceLimitError,
    ) as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
