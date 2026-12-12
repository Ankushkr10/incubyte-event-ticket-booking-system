from datetime import datetime, timedelta, timezone


def test_admin_can_create_event(client, admin_auth, event_data):
    result = client.post('/api/events', json=event_data, headers=admin_auth)
    assert result.status_code == 201
    assert result.json()['event_code'] == 'MUSIC-001'
    assert result.json()['id'] > 0


def test_non_admin_cannot_manage_events(client, auth, event):
    assert client.post('/api/events', json={'name': 'No'}, headers=auth).status_code == 403
    assert client.put(f"/api/events/{event['id']}", json={'name': 'Changed'}, headers=auth).status_code == 403
    assert client.delete(f"/api/events/{event['id']}", headers=auth).status_code == 403
    assert client.post(f"/api/events/{event['id']}/add-seats", json={'seats': 5}, headers=auth).status_code == 403


def test_duplicate_event_code_create_and_update_rejected(client, admin_auth, event, event_data):
    duplicated = client.post('/api/events', json=event_data, headers=admin_auth)
    assert duplicated.status_code == 409
    assert 'code' in duplicated.json()['detail'].lower()
    second = {**event_data, 'event_code': 'CONF-002', 'name': 'Tech Meetup'}
    created = client.post('/api/events', json=second, headers=admin_auth).json()
    changed = client.put(f"/api/events/{created['id']}", json={'event_code': event['event_code']}, headers=admin_auth)
    assert changed.status_code == 409


def test_search_filters_name_venue_category_date_price(client, auth, event):
    assert len(client.get('/api/events', headers=auth).json()) == 1
    cases = [
        ('name=night', 1), ('venue=city', 1), ('category=concert', 1),
        ('min_price=400&max_price=500', 1), ('min_price=500', 0),
        ('category=sports', 0),
        ('from_date=2099-01-01', 0),
        ('to_date=2000-01-01', 0),
    ]
    for query, expected in cases:
        response = client.get('/api/events/search?' + query, headers=auth)
        assert response.status_code == 200
        assert len(response.json()) == expected, query


def test_admin_update_add_seats_and_delete(client, admin_auth, event):
    event_id = event['id']
    updated = client.put(f'/api/events/{event_id}', json={'name': 'Updated Fest', 'ticket_price': '600.00'}, headers=admin_auth)
    assert updated.status_code == 200
    assert updated.json()['name'] == 'Updated Fest'
    extended = client.post(f'/api/events/{event_id}/add-seats', json={'seats': 8}, headers=admin_auth)
    assert extended.status_code == 200
    assert extended.json()['seats_available'] == 20
    assert client.delete(f'/api/events/{event_id}', headers=admin_auth).status_code == 204
    assert client.get('/api/events', headers=admin_auth).json() == []


def test_invalid_event_values_and_seat_adjustment(client, admin_auth, event_data, event):
    invalid_event = {**event_data, 'event_code': 'X', 'ticket_price': -10}
    assert client.post('/api/events', json=invalid_event, headers=admin_auth).status_code == 422
    for seats in [0, -1, 1.5, True]:
        assert client.post(f"/api/events/{event['id']}/add-seats", json={'seats': seats}, headers=admin_auth).status_code == 422


def test_events_exclude_started_events(client, db, auth, event):
    from app.models import Event
    from datetime import datetime, timedelta, timezone
    past = Event(event_code='PAST-1', name='Past Party', venue='Old Venue', category='concert',
                 date_time=datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(hours=2),
                 ticket_price=50, seats_available=10, description='')
    db.add(past)
    db.commit()
    assert len(client.get('/api/events', headers=auth).json()) == 1


def test_event_cannot_be_deleted_if_booked(client, admin_auth, auth, event):
    assert client.post(f"/api/events/{event['id']}/book", json={'tickets': 1}, headers=auth).status_code == 201
    result = client.delete(f"/api/events/{event['id']}", headers=admin_auth)
    assert result.status_code == 409


def test_event_code_is_unique_even_with_different_letter_case(client, admin_auth, event, event_data):
    """Event codes are identifiers; accidental case differences should not duplicate them."""
    duplicated = {**event_data, 'event_code': 'music-001', 'name': 'Another Music Fest'}
    result = client.post('/api/events', json=duplicated, headers=admin_auth)
    assert result.status_code == 409
