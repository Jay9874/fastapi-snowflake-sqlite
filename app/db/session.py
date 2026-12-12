from collections.abc import Generator
from contextlib import contextmanager

from sqlmodel import Session

from app.db.engine import get_engine, get_snowflake_engine, get_sqlite_engine


def get_session() -> Generator[Session]:
    """FastAPI dependency yielding a Session for the primary configured backend."""
    with Session(get_engine()) as session:
        yield session


def get_sqlite_session() -> Generator[Session]:
    """FastAPI dependency yielding a Session connected to local SQLite."""
    with Session(get_sqlite_engine()) as session:
        yield session


def get_snowflake_session() -> Generator[Session]:
    """FastAPI dependency yielding a Session connected to Snowflake."""
    with Session(get_snowflake_engine()) as session:
        yield session


@contextmanager
def session_scope() -> Generator[Session]:
    """Context manager for scripts and background tasks with automatic commit/rollback."""
    with Session(get_engine()) as session:
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
