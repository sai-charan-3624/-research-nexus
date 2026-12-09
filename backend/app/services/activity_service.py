"""
Live User Activity & Anonymous Visitor Tracking Service.

Tracks unique active browser visitors (before and after login) via anonymous
UUID heartbeats stored in SQLite3 without collecting IP addresses, emails,
names, or other personally identifiable information.
"""

import re
from datetime import datetime, timezone

from app.database.db import get_db

ACTIVE_WINDOW_SECONDS = 60
VISITOR_ID_RE = re.compile(r'^[A-Za-z0-9_-]{16,64}$')


class ActivityValidationError(ValueError):
    """Raised when visitor heartbeat input fails validation."""


def validate_visitor_id(raw_visitor_id: str) -> str:
    """Validate and normalize an anonymous browser visitor identifier."""
    cleaned = (raw_visitor_id or '').strip()
    if not VISITOR_ID_RE.match(cleaned):
        raise ActivityValidationError(
            'visitor_id must be a 16-64 character alphanumeric, hyphen, or underscore identifier.'
        )
    return cleaned


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def _cleanup_expired_visitors(db) -> int:
    """Remove visitor records whose last heartbeat is older than 60 seconds."""
    cursor = db.execute(
        """
        DELETE FROM active_visitors
        WHERE last_seen < strftime('%Y-%m-%dT%H:%M:%SZ', 'now', ?)
        """,
        (f'-{ACTIVE_WINDOW_SECONDS} seconds',),
    )
    return cursor.rowcount or 0


def _ensure_visit_counter(db) -> None:
    db.execute(
        "INSERT OR IGNORE INTO site_metrics (metric_key, metric_value) VALUES ('total_visits', 0)"
    )


def get_live_activity_stats() -> dict:
    """
    Return aggregate public activity metrics without exposing visitor IDs,
    IP addresses, emails, names, or administrative fields.
    """
    db = get_db()
    removed = _cleanup_expired_visitors(db)
    _ensure_visit_counter(db)
    if removed > 0:
        db.commit()

    currently_online = db.execute(
        """
        SELECT COUNT(*)
        FROM active_visitors
        WHERE last_seen >= strftime('%Y-%m-%dT%H:%M:%SZ', 'now', ?)
        """,
        (f'-{ACTIVE_WINDOW_SECONDS} seconds',),
    ).fetchone()[0]
    total_registered_users = db.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    total_visits_row = db.execute(
        "SELECT metric_value FROM site_metrics WHERE metric_key = 'total_visits'"
    ).fetchone()
    total_visits = int(total_visits_row[0]) if total_visits_row is not None else 0

    return {
        'currently_online': int(currently_online),
        'total_registered_users': int(total_registered_users),
        'total_visits': total_visits,
        'active_window_seconds': ACTIVE_WINDOW_SECONDS,
        'last_updated': _utc_now_iso(),
    }


def record_visitor_heartbeat(raw_visitor_id: str) -> dict:
    """
    Upsert an anonymous visitor heartbeat and increment total_visits only when
    the visitor starts a fresh active session (new ID or returning after expiry).
    """
    visitor_id = validate_visitor_id(raw_visitor_id)
    now_iso = _utc_now_iso()
    db = get_db()

    _cleanup_expired_visitors(db)
    _ensure_visit_counter(db)

    cursor = db.execute(
        """
        INSERT OR IGNORE INTO active_visitors (visitor_id, first_seen, last_seen)
        VALUES (?, ?, ?)
        """,
        (visitor_id, now_iso, now_iso),
    )

    if cursor.rowcount == 1:
        db.execute(
            """
            UPDATE site_metrics
            SET metric_value = metric_value + 1,
                updated_at = ?
            WHERE metric_key = 'total_visits'
            """,
            (now_iso,),
        )
    else:
        db.execute(
            """
            UPDATE active_visitors
            SET last_seen = ?
            WHERE visitor_id = ?
            """,
            (now_iso, visitor_id),
        )

    db.commit()
    return get_live_activity_stats()
