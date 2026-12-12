"""Validated API input models; strict integers reject decimals, booleans and numeric strings."""
from datetime import datetime, timezone
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StrictInt, field_validator


def normalized_utc(value: datetime) -> datetime:
    """Persist timestamps in UTC without timezone to keep SQLite comparisons reliable."""
    if value.tzinfo is None:
        raise ValueError('Date and time must include a timezone (for example, +00:00).')
    return value.astimezone(timezone.utc).replace(tzinfo=None)


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    @field_validator('full_name')
    @classmethod
    def clean_name(cls, value: str) -> str:
        if not value.strip():
            raise ValueError('Full name is required.')
        return value.strip()


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    is_admin: bool
    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = 'bearer'
    user: UserOut


class EventFields(BaseModel):
    event_code: str = Field(min_length=2, max_length=60)
    name: str = Field(min_length=2, max_length=160)
    venue: str = Field(min_length=2, max_length=160)
    category: str = Field(min_length=2, max_length=60)
    date_time: datetime
    ticket_price: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    seats_available: StrictInt = Field(ge=0)
    description: str = Field(default='', max_length=3000)

    @field_validator('date_time')
    @classmethod
    def ensure_utc(cls, value: datetime) -> datetime:
        return normalized_utc(value)

    @field_validator('event_code', 'name', 'venue', 'category')
    @classmethod
    def reject_whitespace(cls, value: str, info) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError('Field must have at least two non-whitespace characters.')
        return value.upper() if info.field_name == 'event_code' else value


class EventCreate(EventFields):
    pass


class EventUpdate(BaseModel):
    event_code: str | None = Field(default=None, min_length=2, max_length=60)
    name: str | None = Field(default=None, min_length=2, max_length=160)
    venue: str | None = Field(default=None, min_length=2, max_length=160)
    category: str | None = Field(default=None, min_length=2, max_length=60)
    date_time: datetime | None = None
    ticket_price: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    seats_available: StrictInt | None = Field(default=None, ge=0)
    description: str | None = Field(default=None, max_length=3000)

    @field_validator('date_time')
    @classmethod
    def ensure_utc(cls, value: datetime | None) -> datetime | None:
        return normalized_utc(value) if value is not None else None

    @field_validator('event_code', 'name', 'venue', 'category')
    @classmethod
    def reject_whitespace(cls, value: str | None, info) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if len(value) < 2:
            raise ValueError('Field must have at least two non-whitespace characters.')
        return value.upper() if info.field_name == 'event_code' else value


class EventOut(BaseModel):
    id: int
    event_code: str
    name: str
    venue: str
    category: str
    date_time: datetime
    ticket_price: Decimal
    seats_available: int
    description: str
    model_config = ConfigDict(from_attributes=True)


class BookRequest(BaseModel):
    tickets: StrictInt = Field(ge=1)


class AddSeatsRequest(BaseModel):
    seats: StrictInt = Field(ge=1)


class BookingOut(BaseModel):
    id: int
    event_id: int
    event_name: str
    event_code: str
    venue: str
    event_date_time: datetime
    tickets: int
    total_price: Decimal
    booked_at: datetime
    status: str
