"""CLI wrapper for exporting Alembic migrations to standalone SQL files.

Usage:
    uv run python scripts/export_sql.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.db.sql_exporter import export_all_sql  # noqa: E402

if __name__ == "__main__":
    for path in export_all_sql():
        print(f"Exported {path.relative_to(ROOT_DIR)}")
