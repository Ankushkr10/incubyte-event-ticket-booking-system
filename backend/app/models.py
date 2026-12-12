"""Persistent relational models and constraints."""
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(254), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(300))
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    bookings: Mapped[list['Booking']] = relationship(back_populates='user')


class Event(Base):
    __tablename__ = 'events'
    __table_args__ = (
        UniqueConstraint('event_code', name='uq_event_code'),
        CheckConstraint('seats_available >= 0', name='ck_available_seats'),
        CheckConstraint('ticket_price >= 0', name='ck_ticket_price'),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    event_code: Mapped[str] = mapped_column(String(60), nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    venue: Mapped[str] = mapped_column(String(160), nullable=False)
    category: Mapped[str] = mapped_column(String(60), nullable=False)
    date_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    ticket_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    seats_available: Mapped[int] = mapped_column(Integer, nullable=False)
    description: Mapped[str] = mapped_column(Text, default='', nullable=False)
    bookings: Mapped[list['Booking']] = relationship(back_populates='event')


class Booking(Base):
    __tablename__ = 'bookings'
    __table_args__ = (
        CheckConstraint('tickets >= 1', name='ck_positive_tickets'),
        CheckConstraint("status IN ('confirmed', 'cancelled')", name='ck_booking_status'),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'), nullable=False, index=True)
    event_id: Mapped[int] = mapped_column(ForeignKey('events.id'), nullable=False, index=True)
    tickets: Mapped[int] = mapped_column(Integer, nullable=False)
    total_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    booked_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[str] = mapped_column(String(12), default='confirmed', nullable=False)
    user: Mapped[User] = relationship(back_populates='bookings')
    event: Mapped[Event] = relationship(back_populates='bookings')
