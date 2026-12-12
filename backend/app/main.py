"""REST API for an event ticket booking system.

Booking inventory adjustments are conditional SQL UPDATE statements, so two
buyers cannot both reserve the same last ticket. Seat changes and booking
records share one database transaction.
"""
import os
from contextlib import asynccontextmanager
from datetime import datetime, time, timedelta, timezone
from decimal import Decimal

from fastapi import Depends, FastAPI, HTTPException, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .models import Booking, Event, User
from .schemas import (AddSeatsRequest, BookRequest, BookingOut, EventCreate,
                      EventOut, EventUpdate, LoginRequest, RegisterRequest,
                      TokenResponse, UserOut)
from .security import create_access_token, current_user, hash_password, require_admin, verify_password


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def aware_utc(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc)


def event_out(event: Event) -> EventOut:
    return EventOut.model_validate(event, from_attributes=True).model_copy(update={'date_time': aware_utc(event.date_time)})


def booking_out(booking: Booking) -> BookingOut:
    return BookingOut(
        id=booking.id,
        event_id=booking.event_id,
        event_name=booking.event.name,
        event_code=booking.event.event_code,
        venue=booking.event.venue,
        event_date_time=aware_utc(booking.event.date_time),
        tickets=booking.tickets,
        total_price=booking.total_price,
        booked_at=aware_utc(booking.booked_at),
        status=booking.status,
    )


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title='Ticketly — Event Booking API', version='1.0.0', lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv('FRONTEND_ORIGINS', 'http://localhost:5173,http://127.0.0.1:5173').split(','),
    allow_credentials=True,
    allow_methods=['GET', 'POST', 'PUT', 'DELETE'],
    allow_headers=['Authorization', 'Content-Type'],
)


@app.get('/api/health')
def health_check():
    return {'status': 'ok'}


@app.post('/api/auth/register', response_model=UserOut, status_code=201)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    user = User(
        full_name=payload.full_name,
        email=str(payload.email).lower(),
        password_hash=hash_password(payload.password),
        is_admin=False,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail='An account with this email already exists.') from None
    db.refresh(user)
    return user


@app.post('/api/auth/login', response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == str(payload.email).lower()))
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail='Incorrect email or password.')
    return TokenResponse(access_token=create_access_token(user.id), user=UserOut.model_validate(user))


@app.get('/api/auth/me', response_model=UserOut)
def whoami(user: User = Depends(current_user)):
    return user


def upcoming_events_query():
    return select(Event).where(Event.date_time > utc_now()).order_by(Event.date_time, Event.id)


@app.get('/api/events', response_model=list[EventOut])
def list_events(_user: User = Depends(current_user), db: Session = Depends(get_db)):
    return [event_out(event) for event in db.scalars(upcoming_events_query()).all()]


@app.get('/api/events/search', response_model=list[EventOut])
def search_events(
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    from_date: str | None = None,
    to_date: str | None = None,
    min_price: Decimal | None = Query(default=None, ge=0),
    max_price: Decimal | None = Query(default=None, ge=0),
    _user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    query = upcoming_events_query()
    if name:
        query = query.where(Event.name.ilike(f'%{escape_like(name)}%', escape='\\'))
    if venue:
        query = query.where(Event.venue.ilike(f'%{escape_like(venue)}%', escape='\\'))
    if category:
        query = query.where(Event.category.ilike(f'%{escape_like(category)}%', escape='\\'))
    if from_date:
        query = query.where(Event.date_time >= parse_date(from_date))
    if to_date:
        query = query.where(Event.date_time < parse_date(to_date) + timedelta(days=1))
    if min_price is not None:
        query = query.where(Event.ticket_price >= min_price)
    if max_price is not None:
        query = query.where(Event.ticket_price <= max_price)
    return [event_out(event) for event in db.scalars(query).all()]


def parse_date(value: str) -> datetime:
    try:
        return datetime.combine(__import__('datetime').date.fromisoformat(value), time.min)
    except ValueError:
        raise HTTPException(status_code=422, detail='Dates must use YYYY-MM-DD.') from None


def escape_like(value: str) -> str:
    return value.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')


@app.post('/api/events', response_model=EventOut, status_code=201)
def create_event(payload: EventCreate, _admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    if payload.date_time <= utc_now():
        raise HTTPException(status_code=400, detail='New events must start in the future.')
    event = Event(**payload.model_dump())
    db.add(event)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail='This event code is already in use.') from None
    db.refresh(event)
    return event_out(event)


@app.put('/api/events/{event_id}', response_model=EventOut)
def update_event(event_id: int, payload: EventUpdate, _admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    event = db.get(Event, event_id)
    if event is None:
        raise HTTPException(status_code=404, detail='Event not found.')
    updates = payload.model_dump(exclude_unset=True)
    if any(value is None for value in updates.values()):
        raise HTTPException(status_code=422, detail='Event fields cannot be null.')
    if 'date_time' in updates and updates['date_time'] <= utc_now():
        raise HTTPException(status_code=400, detail='Event must start in the future.')
    for key, value in updates.items():
        setattr(event, key, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail='This event code is already in use.') from None
    db.refresh(event)
    return event_out(event)


@app.delete('/api/events/{event_id}', status_code=204)
def delete_event(event_id: int, _admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    event = db.get(Event, event_id)
    if event is None:
        raise HTTPException(status_code=404, detail='Event not found.')
    if db.scalar(select(func.count(Booking.id)).where(Booking.event_id == event_id)):
        raise HTTPException(status_code=409, detail='Events with booking history cannot be deleted.')
    db.delete(event)
    db.commit()
    return Response(status_code=204)


@app.post('/api/events/{event_id}/add-seats', response_model=EventOut)
def add_seats(event_id: int, payload: AddSeatsRequest, _admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    result = db.execute(update(Event).where(Event.id == event_id).values(seats_available=Event.seats_available + payload.seats))
    if result.rowcount == 0:
        db.rollback()
        raise HTTPException(status_code=404, detail='Event not found.')
    db.commit()
    return event_out(db.get(Event, event_id))


@app.post('/api/events/{event_id}/book', response_model=BookingOut, status_code=201)
def book_tickets(event_id: int, payload: BookRequest, user: User = Depends(current_user), db: Session = Depends(get_db)):
    event = db.get(Event, event_id)
    if event is None:
        raise HTTPException(status_code=404, detail='Event not found.')
    if event.date_time <= utc_now():
        raise HTTPException(status_code=400, detail='This event has already started.')

    # Conditional update guards inventory against simultaneous buyers.
    reserved = db.execute(
        update(Event)
        .where(Event.id == event_id, Event.date_time > utc_now(), Event.seats_available >= payload.tickets)
        .values(seats_available=Event.seats_available - payload.tickets)
    )
    if reserved.rowcount != 1:
        db.rollback()
        raise HTTPException(status_code=409, detail='Not enough tickets are available for this event.')

    booking = Booking(
        user_id=user.id,
        event_id=event.id,
        tickets=payload.tickets,
        total_price=event.ticket_price * payload.tickets,
        booked_at=utc_now(),
        status='confirmed',
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking_out(booking)


@app.get('/api/bookings/me', response_model=list[BookingOut])
def my_bookings(user: User = Depends(current_user), db: Session = Depends(get_db)):
    query = select(Booking).where(Booking.user_id == user.id).order_by(Booking.booked_at.desc(), Booking.id.desc())
    return [booking_out(booking) for booking in db.scalars(query).all()]


@app.post('/api/bookings/{booking_id}/cancel', response_model=BookingOut)
def cancel_booking(booking_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    booking = db.get(Booking, booking_id)
    if booking is None:
        raise HTTPException(status_code=404, detail='Booking not found.')
    if booking.user_id != user.id:
        raise HTTPException(status_code=403, detail='You can only cancel your own bookings.')
    if booking.status == 'cancelled':
        raise HTTPException(status_code=409, detail='This booking has already been cancelled.')
    if booking.event.date_time <= utc_now():
        raise HTTPException(status_code=400, detail='Bookings cannot be cancelled after the event starts.')

    # Update status only once; exactly one seat restoration per cancellation.
    changed = db.execute(
        update(Booking).where(Booking.id == booking_id, Booking.status == 'confirmed').values(status='cancelled')
    )
    if changed.rowcount != 1:
        db.rollback()
        raise HTTPException(status_code=409, detail='This booking has already been cancelled.')
    db.execute(update(Event).where(Event.id == booking.event_id).values(seats_available=Event.seats_available + booking.tickets))
    db.commit()
    db.refresh(booking)
    return booking_out(booking)
