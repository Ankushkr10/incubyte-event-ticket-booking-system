from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app
from app.models import User
from app.security import hash_password


@pytest.fixture
def db(tmp_path: Path):
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine, expire_on_commit=False)()
    yield session
    session.close()
    engine.dispose()


@pytest.fixture
def client(db):
    def override_db():
        yield db

    app.dependency_overrides[get_db] = override_db
    with TestClient(app) as api:
        yield api
    app.dependency_overrides.clear()


@pytest.fixture
def user_token(client):
    created = client.post('/api/auth/register', json={
        'full_name': 'Test Member', 'email': 'member@example.com', 'password': 'strongpass123'
    })
    assert created.status_code == 201, created.text
    logged = client.post('/api/auth/login', json={'email': 'member@example.com', 'password': 'strongpass123'})
    assert logged.status_code == 200
    return logged.json()['access_token']


@pytest.fixture
def admin_token(client, db):
    db.add(User(full_name='Event Admin', email='admin@example.com', password_hash=hash_password('strongpass123'), is_admin=True))
    db.commit()
    result = client.post('/api/auth/login', json={'email': 'admin@example.com', 'password': 'strongpass123'})
    assert result.status_code == 200
    return result.json()['access_token']


@pytest.fixture
def auth(user_token):
    return {'Authorization': f'Bearer {user_token}'}


@pytest.fixture
def admin_auth(admin_token):
    return {'Authorization': f'Bearer {admin_token}'}


@pytest.fixture
def event_data():
    return {
        'event_code': 'MUSIC-001',
        'name': 'Midnight Music Fest',
        'venue': 'City Arena',
        'category': 'concert',
        'date_time': (datetime.now(timezone.utc) + timedelta(days=15)).isoformat(),
        'ticket_price': '499.50',
        'seats_available': 12,
        'description': 'An electrifying night with local artists.',
    }


@pytest.fixture
def event(client, admin_auth, event_data):
    result = client.post('/api/events', json=event_data, headers=admin_auth)
    assert result.status_code == 201, result.text
    return result.json()
