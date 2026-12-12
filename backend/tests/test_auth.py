def test_register_and_login(client):
    registered = client.post('/api/auth/register', json={
        'full_name': 'Alice Wonder', 'email': 'Alice@Example.com', 'password': 'safePassword9'
    })
    assert registered.status_code == 201
    assert registered.json()['email'] == 'alice@example.com'
    assert 'password' not in str(registered.json())

    logged_in = client.post('/api/auth/login', json={'email': 'alice@example.com', 'password': 'safePassword9'})
    assert logged_in.status_code == 200
    assert logged_in.json()['token_type'] == 'bearer'
    assert logged_in.json()['access_token']
    assert logged_in.json()['user']['is_admin'] is False


def test_duplicate_registration_is_rejected(client, user_token):
    result = client.post('/api/auth/register', json={
        'full_name': 'Another User', 'email': 'MEMBER@example.com', 'password': 'safePassword9'
    })
    assert result.status_code == 409


def test_bad_credentials_are_rejected(client, user_token):
    result = client.post('/api/auth/login', json={'email': 'member@example.com', 'password': 'not-the-password'})
    assert result.status_code == 401


def test_registration_cannot_create_admin(client):
    result = client.post('/api/auth/register', json={
        'full_name': 'Mallory', 'email': 'mallory@example.com', 'password': 'strongpass123', 'is_admin': True
    })
    assert result.status_code == 201
    assert result.json()['is_admin'] is False


def test_weak_password_rejected(client):
    result = client.post('/api/auth/register', json={
        'full_name': 'Foo', 'email': 'foo@example.com', 'password': '123'
    })
    assert result.status_code == 422


def test_missing_or_invalid_token_rejected(client):
    assert client.get('/api/events').status_code == 401
    assert client.get('/api/events', headers={'Authorization': 'Bearer invalid.jwt.token'}).status_code == 401
