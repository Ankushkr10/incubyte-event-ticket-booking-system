"""Integration test: two independent buyers compete for the final seat."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app
from app.models import Booking, Event, User
from app.security import create_access_token, hash_password


def test_two_buyers_cannot_book_the_same_last_seat(tmp_path):
    engine = create_engine(
        f"sqlite:///{tmp_path / 'concurrent.db'}",
        connect_args={'check_same_thread': False, 'timeout': 30},
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine)
    with factory() as db:
        users = [
            User(full_name='First Buyer', email='first@example.com', password_hash=hash_password('password123')),
            User(full_name='Second Buyer', email='second@example.com', password_hash=hash_password('password123')),
        ]
        db.add_all(users)
        db.add(Event(event_code='LAST-1', name='Final Seat', venue='Auditorium',
                     category='theatre', date_time=datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(days=1),
                     ticket_price=100, seats_available=1, description=''))
        db.commit()
        buyer_ids = [user.id for user in users]
        event_id = db.scalar(select(Event.id).where(Event.event_code == 'LAST-1'))

    def independent_session():
        with factory() as db:
            yield db

    app.dependency_overrides[get_db] = independent_session
    try:
        with TestClient(app) as client:
            def buy(user_id):
                return client.post(
                    f'/api/events/{event_id}/book', json={'tickets': 1},
                    headers={'Authorization': f'Bearer {create_access_token(user_id)}'},
                ).status_code

            with ThreadPoolExecutor(max_workers=2) as pool:
                statuses = list(pool.map(buy, buyer_ids))

        assert sorted(statuses) == [201, 409]
        with factory() as db:
            assert db.get(Event, event_id).seats_available == 0
            assert db.scalar(select(func.count(Booking.id))) == 1
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
