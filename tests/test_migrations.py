import io
from pathlib import Path

import pytest
from alembic.config import Config
from pydantic import ValidationError
from sqlalchemy import inspect

from alembic import command
from app.core.config import Settings, get_settings
from app.db.engine import build_engine
from scripts.export_sql import export_all_sql


def _make_alembic_config(stdout: io.StringIO | None = None) -> Config:
    cfg = Config("alembic.ini", stdout=stdout or io.StringIO())
    return cfg


def test_sqlite_alembic_upgrade_and_downgrade(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    db_file = tmp_path / "migrated.db"
    monkeypatch.setenv("DB_BACKEND", "sqlite")
    monkeypatch.setenv("SQLITE_URL", f"sqlite:///{db_file}")
    monkeypatch.setenv("ALEMBIC_EXPORT_SQL", "0")
    get_settings.cache_clear()

    try:
        cfg = _make_alembic_config()
        command.upgrade(cfg, "head")

        engine = build_engine(get_settings())
        tables = inspect(engine).get_table_names()
        engine.dispose()
        assert "items" in tables
        assert "alembic_version" in tables

        command.downgrade(cfg, "base")
        engine = build_engine(get_settings())
        tables_after_downgrade = inspect(engine).get_table_names()
        engine.dispose()
        assert "items" not in tables_after_downgrade

        command.upgrade(cfg, "head")
    finally:
        get_settings.cache_clear()


def test_snowflake_alembic_offline_ddl_generation(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("DB_BACKEND", "snowflake")
    monkeypatch.setenv("SNOWFLAKE_ACCOUNT", "xy12345.us-east-1")
    monkeypatch.setenv("SNOWFLAKE_USER", "svc_fastapi")
    monkeypatch.setenv("SNOWFLAKE_PASSWORD", "dummy-password")
    monkeypatch.setenv("SNOWFLAKE_DATABASE", "APP_DB")
    monkeypatch.setenv("SNOWFLAKE_SCHEMA", "PUBLIC")
    monkeypatch.setenv("SNOWFLAKE_WAREHOUSE", "COMPUTE_WH")
    get_settings.cache_clear()

    try:
        cfg = _make_alembic_config()
        command.upgrade(cfg, "head", sql=True)
        ddl = capsys.readouterr().out

        assert "CREATE TABLE items" in ddl
        assert "TIMESTAMP_TZ" in ddl
        assert "AUTOINCREMENT" in ddl
        # SnowflakeImpl skips CREATE INDEX on standard tables
        assert "CREATE INDEX" not in ddl
    finally:
        get_settings.cache_clear()


def test_snowflake_settings_validation() -> None:
    with pytest.raises(ValidationError, match="Missing required Snowflake settings"):
        Settings(_env_file=None, db_backend="snowflake")

    valid = Settings(
        _env_file=None,
        db_backend="snowflake",
        snowflake_account="xy12345.us-east-1",
        snowflake_user="svc_fastapi",
        snowflake_password="secret",
        snowflake_database="APP_DB",
        snowflake_warehouse="COMPUTE_WH",
    )
    assert valid.database_url.startswith("snowflake://svc_fastapi:")


def test_export_standalone_sql_files(tmp_path: Path) -> None:
    exported = export_all_sql(output_dir=tmp_path)
    rel_paths = {p.relative_to(tmp_path).as_posix() for p in exported}

    assert "snowflake/all_up.sql" in rel_paths
    assert not (tmp_path / "sqlite").exists()

    sf_sql = (tmp_path / "snowflake/all_up.sql").read_text(encoding="utf-8")
    assert "CREATE TABLE items" in sf_sql
    assert "AUTOINCREMENT" in sf_sql
    assert "CREATE INDEX" not in sf_sql
