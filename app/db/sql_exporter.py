"""Export Alembic migrations to standalone SQL files for SQLite and Snowflake.

Can be run directly (`uv run python -m app.db.sql_exporter`) or automatically
triggered by Alembic's `[post_write_hooks]` on every `alembic revision`.
"""

from __future__ import annotations

import contextlib
import io
import os
from pathlib import Path

from alembic.config import Config
from alembic.script import ScriptDirectory

from alembic import command
from app.core.config import get_settings

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
DEFAULT_OUTPUT_DIR = ROOT_DIR / "migrations_sql"


def _set_backend_env(backend: str) -> dict[str, str | None]:
    """Temporarily set environment variables for offline SQL generation."""
    overrides: dict[str, str] = {"DB_BACKEND": backend}
    if backend == "sqlite":
        overrides["SQLITE_URL"] = "sqlite:///./data/app.db"
    else:
        overrides.setdefault("SNOWFLAKE_ACCOUNT", os.environ.get("SNOWFLAKE_ACCOUNT") or "offline")
        overrides.setdefault("SNOWFLAKE_USER", os.environ.get("SNOWFLAKE_USER") or "offline")
        overrides.setdefault(
            "SNOWFLAKE_PASSWORD", os.environ.get("SNOWFLAKE_PASSWORD") or "offline"
        )
        overrides.setdefault("SNOWFLAKE_DATABASE", os.environ.get("SNOWFLAKE_DATABASE") or "APP_DB")
        overrides.setdefault("SNOWFLAKE_SCHEMA", os.environ.get("SNOWFLAKE_SCHEMA") or "PUBLIC")
        overrides.setdefault(
            "SNOWFLAKE_WAREHOUSE", os.environ.get("SNOWFLAKE_WAREHOUSE") or "COMPUTE_WH"
        )

    previous: dict[str, str | None] = {key: os.environ.get(key) for key in overrides}
    os.environ.update(overrides)
    get_settings.cache_clear()
    return previous


def _restore_env(previous: dict[str, str | None]) -> None:
    for key, value in previous.items():
        if value is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = value
    get_settings.cache_clear()


def _capture_alembic_sql(fn: object, cfg: Config, target: str) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fn(cfg, target, sql=True)  # type: ignore[operator]
    return buf.getvalue().strip() + "\n"


def export_all_sql(output_dir: Path = DEFAULT_OUTPUT_DIR) -> list[Path]:
    """Generate per-revision .up.sql / .down.sql and combined all_up.sql files."""
    cfg = Config(str(ROOT_DIR / "alembic.ini"))
    script_dir = ScriptDirectory.from_config(cfg)
    revisions = list(reversed(list(script_dir.walk_revisions("base", "head"))))

    written_files: list[Path] = []

    for backend in ("snowflake",):
        backend_dir = output_dir / backend
        backend_dir.mkdir(parents=True, exist_ok=True)
        for stale_file in backend_dir.glob("*.sql"):
            stale_file.unlink()
        previous_env = _set_backend_env(backend)

        try:
            for idx, rev in enumerate(revisions, start=1):
                down_rev = rev.down_revision or "base"
                if isinstance(down_rev, tuple):
                    down_rev = down_rev[0]
                slug = (rev.doc or "migration").lower().replace(" ", "_")
                prefix = f"{idx:03d}_{rev.revision}_{slug}"

                up_sql = _capture_alembic_sql(command.upgrade, cfg, f"{down_rev}:{rev.revision}")
                up_path = backend_dir / f"{prefix}.up.sql"
                up_path.write_text(up_sql, encoding="utf-8")
                written_files.append(up_path)

                down_sql = _capture_alembic_sql(
                    command.downgrade, cfg, f"{rev.revision}:{down_rev}"
                )
                down_path = backend_dir / f"{prefix}.down.sql"
                down_path.write_text(down_sql, encoding="utf-8")
                written_files.append(down_path)

            all_up_sql = _capture_alembic_sql(command.upgrade, cfg, "base:head")
            all_up_path = backend_dir / "all_up.sql"
            all_up_path.write_text(all_up_sql, encoding="utf-8")
            written_files.append(all_up_path)
        finally:
            _restore_env(previous_env)

    return written_files


if __name__ == "__main__":
    # Alembic passes the generated revision path as argv[1]; we regenerate all SQL files.
    files = export_all_sql()
    for path in files:
        print(f"Exported {path.relative_to(ROOT_DIR)}")
