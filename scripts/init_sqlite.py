"""Initialize the local SQLite database using SQLModel metadata (no raw SQL).

Usage:
    uv run python scripts/init_sqlite.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from sqlalchemy import inspect  # noqa: E402
from sqlmodel import SQLModel  # noqa: E402

import app.models  # noqa: E402, F401 - register all SQLModel tables
from app.core.config import Settings  # noqa: E402
from app.db.engine import build_engine  # noqa: E402


def init_sqlite_db(sqlite_url: str | None = None) -> list[str]:
    """Create all SQLModel tables in the local SQLite database."""
    base_settings = Settings()
    sqlite_settings = Settings(
        _env_file=None,
        db_backend="sqlite",
        sqlite_url=sqlite_url or base_settings.sqlite_url,
    )
    engine = build_engine(sqlite_settings)
    try:
        SQLModel.metadata.create_all(engine)
        return inspect(engine).get_table_names()
    finally:
        engine.dispose()


if __name__ == "__main__":
    tables = init_sqlite_db()
    print(f"SQLite database initialized. Tables: {', '.join(tables)}")
