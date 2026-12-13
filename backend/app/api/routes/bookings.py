from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, status

from app.api.dependencies import CurrentUser, DatabaseSession
from app.schemas.booking import (
    BookingHistoryResponse,
    BookingResponse,
)
from app.services.booking_service import (
    BookingAlreadyCancelledError,
    BookingNotFoundError,
    BookingOwnershipError,
    BookingService,
    EventAlreadyStartedError,
    SeatRestorationError,
)

router = APIRouter(
    prefix="/api/bookings",
    tags=["Bookings"],
)


@router.get(
    "/me",
    response_model=list[BookingHistoryResponse],
)
def list_my_bookings(
    db: DatabaseSession,
    user: CurrentUser,
):
    service = BookingService(db)

    return service.list_my_bookings(user.id)


@router.post(
    "/{booking_id}/cancel",
    response_model=BookingResponse,
    status_code=status.HTTP_200_OK,
)
def cancel_booking(
    booking_id: Annotated[
        int,
        Path(gt=0, le=2**63 - 1),
    ],
    db: DatabaseSession,
    user: CurrentUser,
):
    service = BookingService(db)

    try:
        return service.cancel_booking(
            booking_id=booking_id,
            user_id=user.id,
        )

    except BookingNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    except BookingOwnershipError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc

    except (
        BookingAlreadyCancelledError,
        EventAlreadyStartedError,
        SeatRestorationError,
    ) as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
