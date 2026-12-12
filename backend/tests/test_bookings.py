from datetime import datetime, timedelta, timezone


def test_booking_decrements_seats_and_records_snapshot(client, auth, event):
    response = client.post(f"/api/events/{event['id']}/book", json={'tickets': 2}, headers=auth)
    assert response.status_code == 201, response.text
    booking = response.json()
    assert booking['status'] == 'confirmed'
    assert booking['tickets'] == 2
    assert float(booking['total_price']) == 999.0
    assert booking['booked_at']
    assert booking['event_name'] == event['name']
    assert len(client.get('/api/bookings/me', headers=auth).json()) == 1
    available = client.get('/api/events', headers=auth).json()[0]['seats_available']
    assert available == 10


def test_invalid_ticket_counts_do_not_change_seats(client, auth, event):
    for tickets in (0, -1, 13, 1.5, True, '2'):
        result = client.post(f"/api/events/{event['id']}/book", json={'tickets': tickets}, headers=auth)
        assert result.status_code in (400, 409, 422), (tickets, result.text)
        available = client.get('/api/events', headers=auth).json()[0]['seats_available']
        assert available == 12


def test_sold_out_event_rejects_booking(client, auth, event):
    assert client.post(f"/api/events/{event['id']}/book", json={'tickets': 12}, headers=auth).status_code == 201
    result = client.post(f"/api/events/{event['id']}/book", json={'tickets': 1}, headers=auth)
    assert result.status_code == 409


def test_past_event_cannot_be_booked(client, auth, db):
    from app.models import Event
    past = Event(event_code='PAST-2', name='Yesterday', venue='Theatre', category='theatre',
                 date_time=datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=1),
                 ticket_price=100, seats_available=9, description='')
    db.add(past)
    db.commit()
    result = client.post(f'/api/events/{past.id}/book', json={'tickets': 1}, headers=auth)
    assert result.status_code == 400
    db.refresh(past)
    assert past.seats_available == 9


def test_cancel_restores_seats_once(client, auth, event):
    booked = client.post(f"/api/events/{event['id']}/book", json={'tickets': 3}, headers=auth).json()
    path = f"/api/bookings/{booked['id']}/cancel"
    cancelled = client.post(path, headers=auth)
    assert cancelled.status_code == 200
    assert cancelled.json()['status'] == 'cancelled'
    assert client.get('/api/events', headers=auth).json()[0]['seats_available'] == 12
    assert client.post(path, headers=auth).status_code == 409
    assert client.get('/api/events', headers=auth).json()[0]['seats_available'] == 12


def test_only_owner_can_cancel(client, auth, event):
    booking = client.post(f"/api/events/{event['id']}/book", json={'tickets': 2}, headers=auth).json()
    created = client.post('/api/auth/register', json={
        'full_name': 'Other Person', 'email': 'other@example.com', 'password': 'pass12345'
    })
    assert created.status_code == 201
    other = client.post('/api/auth/login', json={'email': 'other@example.com', 'password': 'pass12345'}).json()['access_token']
    headers = {'Authorization': f'Bearer {other}'}
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=headers).status_code == 403
    assert client.get('/api/bookings/me', headers=headers).json() == []


def test_no_cancellation_after_event_start(client, auth, event, db):
    from app.models import Event
    booking = client.post(f"/api/events/{event['id']}/book", json={'tickets': 2}, headers=auth).json()
    db_event = db.get(Event, event['id'])
    db_event.date_time = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(minutes=1)
    db.commit()
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=auth).status_code == 400


def test_booking_total_is_unchanged_after_event_price_update(client, auth, admin_auth, event):
    booking = client.post(f"/api/events/{event['id']}/book", json={'tickets': 2}, headers=auth).json()
    changed = client.put(f"/api/events/{event['id']}", json={'ticket_price': '990.00'}, headers=admin_auth)
    assert changed.status_code == 200
    old_booking = client.get('/api/bookings/me', headers=auth).json()[0]
    assert old_booking['total_price'] == booking['total_price']


def test_unknown_event_or_booking_returns_404(client, auth):
    assert client.post('/api/events/999/book', json={'tickets': 1}, headers=auth).status_code == 404
    assert client.post('/api/bookings/999/cancel', headers=auth).status_code == 404
