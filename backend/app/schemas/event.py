from datetime import UTC, date, datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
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


class EventSearchFilters(BaseModel):
    name: str | None = Field(
        default=None,
        max_length=150,
    )

    venue: str | None = Field(
        default=None,
        max_length=200,
    )

    category: str | None = Field(
        default=None,
        max_length=100,
    )

    date_from: date | None = None

    date_to: date | None = None

    min_price: int | None = Field(
        default=None,
        ge=0,
        le=2**63 - 1,
    )

    max_price: int | None = Field(
        default=None,
        ge=0,
        le=2**63 - 1,
    )

    @field_validator("name", "venue", "category")
    @classmethod
    def normalize_filter(
        cls,
        value: str | None,
    ) -> str | None:
        if value is None:
            return None

        return value.strip() or None

    @model_validator(mode="after")
    def validate_ranges(self):
        if (
            self.min_price is not None
            and self.max_price is not None
            and self.min_price > self.max_price
        ):
            raise ValueError("Minimum price cannot exceed maximum price")

        if (
            self.date_from is not None
            and self.date_to is not None
            and self.date_from > self.date_to
        ):
            raise ValueError("Start date cannot exceed end date")

        return self


class AddSeatsRequest(BaseModel):
    seats: int = Field(
        gt=0,
        strict=True,
        le=2**63 - 1,
    )
