from __future__ import annotations

from contextlib import contextmanager

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from src.config import settings

_engine: Engine | None = None


def get_engine() -> Engine:
    global _engine
    if _engine is None:
        if not settings.has_database:
            raise RuntimeError(
                "DATABASE_URL is not configured. Set it to a Postgres DSN to use "
                "advisory-lock-backed reference generation (see docker-compose.yml)."
            )
        _engine = create_engine(settings.database_url, pool_pre_ping=True)
    return _engine


@contextmanager
def advisory_lock(lock_key: int):
    """Postgres session-level advisory lock. Blocks until acquired, held for the
    duration of the `with` block, released automatically on exit (even on error).
    Used to serialize reference-number generation across concurrent requests
    without a full table lock.
    """
    engine = get_engine()
    with engine.connect() as conn:
        conn.execute(text("SELECT pg_advisory_lock(:key)"), {"key": lock_key})
        try:
            yield conn
        finally:
            conn.execute(text("SELECT pg_advisory_unlock(:key)"), {"key": lock_key})
