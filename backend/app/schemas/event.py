from datetime import UTC, datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


class EventCreate(BaseModel):
    event_code: str = Field(
        min_length=1,
        max_length=50,
    )

    name: str = Field(
        min_length=1,
        max_length=150,
    )

    venue: str = Field(
        min_length=1,
        max_length=200,
    )

    category: str = Field(
        min_length=1,
        max_length=100,
    )

    event_datetime: datetime

    ticket_price: int = Field(
        ge=0,
        strict=True,
        le=2**63 - 1,
    )

    available_seats: int = Field(
        ge=0,
        strict=True,
        le=2**63 - 1,
    )

    @field_validator(
        "event_code",
        "name",
        "venue",
        "category",
        mode="before",
    )
    @classmethod
    def normalize_text(cls, value):
        if isinstance(value, str):
            return value.strip()

        return value

    @field_validator("event_datetime")
    @classmethod
    def normalize_datetime(
        cls,
        value: datetime,
    ) -> datetime:
        if value.tzinfo is None:
            raise ValueError("Event datetime must include a timezone")

        return value.astimezone(UTC)


class EventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_code: str
    name: str
    venue: str
    category: str
    event_datetime: datetime
    ticket_price: int
    available_seats: int

    @field_validator("event_datetime")
    @classmethod
    def restore_utc(
        cls,
        value: datetime,
    ) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)

        return value.astimezone(UTC)
