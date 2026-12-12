import os
import subprocess
import sys
from logging.config import fileConfig

from sqlmodel import SQLModel

import app.db.alembic_snowflake  # noqa: F401 - registers SnowflakeImpl
import app.models  # noqa: F401 - registers all SQLModel tables on metadata
from alembic import context
from app.core.config import get_settings
from app.db.base import UTCDateTime
from app.db.engine import build_engine

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = SQLModel.metadata


def render_item(type_: str, obj: object, autogen_context: object) -> str | bool:
    """Render custom SQLAlchemy types as standard dialect-agnostic types in migrations."""
    if type_ == "type" and isinstance(obj, UTCDateTime):
        return "sa.DateTime(timezone=True)"
    return False


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode (SQL script generation)."""
    settings = get_settings()
    context.configure(
        url=settings.database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        render_as_batch=(settings.db_backend == "sqlite"),
        render_item=render_item,
        compare_type=False,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode against the configured backend."""
    settings = get_settings()
    connectable = build_engine(settings)
    applied_upgrade = False

    def _on_version_apply(
        *,
        ctx: object,  # noqa: ARG001
        step: object,
        heads: object,  # noqa: ARG001
        run_args: object,  # noqa: ARG001
    ) -> None:
        nonlocal applied_upgrade
        if getattr(step, "is_upgrade", False):
            applied_upgrade = True

    try:
        with connectable.connect() as connection:
            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                render_as_batch=(settings.db_backend == "sqlite"),
                render_item=render_item,
                compare_type=False,
                on_version_apply=_on_version_apply,
            )

            with context.begin_transaction():
                context.run_migrations()
    finally:
        connectable.dispose()

    # When migrating Snowflake online, also keep the local SQLite DB in sync
    # in a separate process so Alembic's EnvironmentContext proxy never collides.
    if settings.db_backend == "snowflake" and os.environ.get("ALEMBIC_SYNC_SQLITE", "1") == "1":
        sqlite_env = os.environ.copy()
        sqlite_env["DB_BACKEND"] = "sqlite"
        sqlite_env["SQLITE_URL"] = settings.sqlite_url
        sqlite_env["ALEMBIC_EXPORT_SQL"] = "0"
        subprocess.run(
            [sys.executable, "-m", "alembic", "upgrade", "head"],
            env=sqlite_env,
            check=True,
        )

    if applied_upgrade and os.environ.get("ALEMBIC_EXPORT_SQL", "1") == "1":
        subprocess.run(
            [sys.executable, "-m", "app.db.sql_exporter"],
            check=True,
        )


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
