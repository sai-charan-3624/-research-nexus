import sqlite3
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from app import create_app
from app.config import TestingConfig


@pytest.fixture()
def app(tmp_path):
    class IsolatedActivityConfig(TestingConfig):
        DATABASE_PATH = str(tmp_path / 'activity_test.db')
        UPLOAD_FOLDER = str(tmp_path / 'uploads')
        CHROMA_PERSIST_DIR = str(tmp_path / 'chroma_db')

    return create_app(IsolatedActivityConfig)


@pytest.fixture()
def client(app):
    return TestClient(app)


def test_anonymous_heartbeat_multiple_visitors_and_duplicate_tabs(client):
    init_stats = client.get('/api/activity/stats')
    assert init_stats.status_code == 200
    assert init_stats.json()['currently_online'] == 0
    assert init_stats.json()['total_visits'] == 0
    assert init_stats.json()['total_registered_users'] == 0

    v1 = 'visitor_qr_phone_0001_aaaa'
    v2 = 'visitor_qr_phone_0002_bbbb'

    # First visitor opens page (without registering/logging in)
    hb1 = client.post('/api/activity/heartbeat', json={'visitor_id': v1})
    assert hb1.status_code == 200
    data1 = hb1.json()
    assert data1['currently_online'] == 1
    assert data1['total_visits'] == 1
    assert data1['active_window_seconds'] == 60
    assert data1['last_updated']

    # Same browser opens duplicate tab -> same visitor_id must NOT inflate count or visits
    hb1_dup = client.post('/api/activity/heartbeat', json={'visitor_id': v1})
    assert hb1_dup.status_code == 200
    assert hb1_dup.json()['currently_online'] == 1
    assert hb1_dup.json()['total_visits'] == 1

    # Second classmate scans QR code
    hb2 = client.post('/api/activity/heartbeat', json={'visitor_id': v2})
    assert hb2.status_code == 200
    assert hb2.json()['currently_online'] == 2
    assert hb2.json()['total_visits'] == 2

    # Registering a user updates total_registered_users cleanly
    reg = client.post(
        '/api/auth/register',
        json={
            'full_name': 'A. Sharma',
            'email': 'asharma@college.edu',
            'password': 'StrongPassword123!',
            'institution': 'CSE',
        },
    )
    assert reg.status_code == 201

    stats = client.get('/api/activity/stats').json()
    assert stats['currently_online'] == 2
    assert stats['total_registered_users'] == 1
    assert stats['total_visits'] == 2


def test_inactive_visitor_expires_after_60_seconds_and_cleanup(app, client):
    v1 = 'visitor_expire_test_0001'
    v2 = 'visitor_active_test_0002'

    assert client.post('/api/activity/heartbeat', json={'visitor_id': v1}).status_code == 200
    assert client.post('/api/activity/heartbeat', json={'visitor_id': v2}).status_code == 200
    assert client.get('/api/activity/stats').json()['currently_online'] == 2

    # Age v1 past the 60-second active window
    stale_ts = (datetime.now(timezone.utc) - timedelta(seconds=75)).strftime('%Y-%m-%dT%H:%M:%SZ')
    conn = sqlite3.connect(app.state.config['DATABASE_PATH'])
    try:
        conn.execute('UPDATE active_visitors SET last_seen = ? WHERE visitor_id = ?', (stale_ts, v1))
        conn.commit()
    finally:
        conn.close()

    # Stats query cleans up expired record and drops count to 1 while preserving total_visits
    after_expiry = client.get('/api/activity/stats').json()
    assert after_expiry['currently_online'] == 1
    assert after_expiry['total_visits'] == 2

    conn = sqlite3.connect(app.state.config['DATABASE_PATH'])
    try:
        remaining = [row[0] for row in conn.execute('SELECT visitor_id FROM active_visitors').fetchall()]
        assert remaining == [v2]
    finally:
        conn.close()

    # Returning visitor after expiration starts a fresh visit
    revisit = client.post('/api/activity/heartbeat', json={'visitor_id': v1}).json()
    assert revisit['currently_online'] == 2
    assert revisit['total_visits'] == 3


def test_activity_validation_privacy_and_anti_manipulation(client):
    # Register a user with PII that must never leak in public activity endpoints
    client.post(
        '/api/auth/register',
        json={
            'full_name': 'Confidential Researcher',
            'email': 'secret.student@university.edu',
            'password': 'StrongPassword123!',
            'institution': 'Secret Lab',
        },
    )

    secret_visitor = 'anon_visitor_id_9876543210'
    hb = client.post('/api/activity/heartbeat', json={'visitor_id': secret_visitor})
    assert hb.status_code == 200

    stats_resp = client.get('/api/activity/stats')
    assert stats_resp.status_code == 200
    body_text = stats_resp.text
    assert secret_visitor not in body_text
    assert 'secret.student@university.edu' not in body_text
    assert 'Confidential Researcher' not in body_text
    assert 'ip' not in stats_resp.json()

    # Invalid / short / malformed visitor IDs rejected cleanly
    assert client.post('/api/activity/heartbeat', json={'visitor_id': 'short'}).status_code == 400
    assert client.post('/api/activity/heartbeat', json={'visitor_id': 'bad$id!with*chars'}).status_code == 400

    # Extra manipulation fields rejected cleanly
    assert (
        client.post(
            '/api/activity/heartbeat',
            json={'visitor_id': secret_visitor, 'currently_online': 999},
        ).status_code
        == 400
    )
    assert client.get('/api/activity/stats').json()['currently_online'] == 1
