from datetime import UTC, datetime
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)

from app.schemas.event import EventResponse


class BookingRequest(BaseModel):
    tickets: int = Field(
        gt=0,
        strict=True,
        le=2**63 - 1,
    )


class BookingResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    user_id: int
    event_id: int
    ticket_count: int
    total_price: int
    booked_at: datetime
    status: Literal["confirmed", "cancelled"]

    @field_validator("booked_at")
    @classmethod
    def restore_utc(
        cls,
        value: datetime,
    ) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)

        return value.astimezone(UTC)


class BookingHistoryResponse(BookingResponse):
    event: EventResponse
