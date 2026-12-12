"""Additional regression checks for authentication, filtering, and ownership."""
from datetime import datetime, timedelta, timezone

import jwt

from app.security import JWT_ALGORITHM, JWT_SECRET


def test_expired_jwt_cannot_access_events(client):
    expired = jwt.encode({
        'sub': '100', 'exp': datetime.now(timezone.utc) - timedelta(minutes=1),
    }, JWT_SECRET, algorithm=JWT_ALGORITHM)
    result = client.get('/api/events', headers={'Authorization': f'Bearer {expired}'})
    assert result.status_code == 401


def test_bookings_need_authentication(client):
    assert client.get('/api/bookings/me').status_code == 401
    assert client.post('/api/bookings/15/cancel').status_code == 401


def test_admin_cannot_create_past_event(client, admin_auth, event_data):
    old_event = {**event_data, 'date_time': '2020-01-01T12:00:00+00:00'}
    response = client.post('/api/events', json=old_event, headers=admin_auth)
    assert response.status_code == 400


def test_update_rejects_past_event_date(client, admin_auth, event):
    response = client.put(f"/api/events/{event['id']}", json={
        'date_time': '2020-01-01T12:00:00+00:00',
    }, headers=admin_auth)
    assert response.status_code == 400


def test_date_without_timezone_is_rejected(client, admin_auth, event_data):
    result = client.post('/api/events', json={
        **event_data, 'date_time': '2027-07-11T12:00:00',
    }, headers=admin_auth)
    assert result.status_code == 422


def test_invalid_search_date_returns_422(client, auth):
    assert client.get('/api/events/search?from_date=not-a-date', headers=auth).status_code == 422


def test_search_treats_percent_as_literal(client, auth, event):
    result = client.get('/api/events/search?name=%25', headers=auth)
    assert result.status_code == 200
    assert result.json() == []


def test_cancelled_bookings_still_exist_and_cannot_be_deleted(client, auth, admin_auth, event):
    booked = client.post(f"/api/events/{event['id']}/book", json={'tickets': 1}, headers=auth).json()
    assert client.post(f"/api/bookings/{booked['id']}/cancel", headers=auth).status_code == 200
    history = client.get('/api/bookings/me', headers=auth).json()
    assert len(history) == 1 and history[0]['status'] == 'cancelled'
    assert client.delete(f"/api/events/{event['id']}", headers=admin_auth).status_code == 409


def test_missing_event_admin_operations_return_404(client, admin_auth):
    assert client.put('/api/events/9999', json={'name': 'Changed'}, headers=admin_auth).status_code == 404
    assert client.delete('/api/events/9999', headers=admin_auth).status_code == 404
    assert client.post('/api/events/9999/add-seats', json={'seats': 2}, headers=admin_auth).status_code == 404
