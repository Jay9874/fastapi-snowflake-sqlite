from pathlib import Path
from typing import Any

from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import serialization
from sqlalchemy import Engine, event
from sqlalchemy.engine import make_url
from sqlmodel import create_engine

from app.core.config import Settings, get_settings

_engines: dict[str, Engine] = {}


def _load_snowflake_private_key(path: str, passphrase: str | None) -> bytes:
    """Load a PEM private key in DER PKCS8 format for Snowflake key-pair auth."""
    key_bytes = Path(path).expanduser().read_bytes()
    password = passphrase.encode("utf-8") if passphrase else None
    private_key = serialization.load_pem_private_key(
        key_bytes,
        password=password,
        backend=default_backend(),
    )
    return private_key.private_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )


def _configure_sqlite_engine(engine: Engine, is_memory: bool) -> None:
    """Enable foreign keys and WAL mode on SQLite connections."""

    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(dbapi_connection: Any, _connection_record: Any) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        if not is_memory:
            cursor.execute("PRAGMA journal_mode=WAL")
        cursor.close()


def build_sqlite_engine(settings: Settings) -> Engine:
    """Create a SQLAlchemy/SQLModel engine for local SQLite."""
    url = make_url(settings.sqlite_url)
    db_path = url.database
    is_memory = not db_path or db_path == ":memory:"
    if not is_memory and db_path:
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    engine = create_engine(
        settings.sqlite_url,
        echo=settings.db_echo,
        connect_args={"check_same_thread": False},
    )
    _configure_sqlite_engine(engine, is_memory=is_memory)
    return engine


def build_snowflake_engine(settings: Settings) -> Engine:
    """Create a SQLAlchemy/SQLModel engine for Snowflake."""
    sf_url = settings.snowflake_database_url
    if not sf_url:
        raise RuntimeError("Snowflake is not configured in settings.")

    import snowflake.sqlalchemy  # noqa: F401 - registers snowflake dialect

    connect_args: dict[str, Any] = {}
    if settings.snowflake_private_key_path:
        connect_args["private_key"] = _load_snowflake_private_key(
            settings.snowflake_private_key_path,
            settings.snowflake_private_key_passphrase,
        )

    return create_engine(
        sf_url,
        echo=settings.db_echo,
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        pool_recycle=settings.db_pool_recycle,
        pool_pre_ping=True,
        connect_args=connect_args,
    )


def build_engine(settings: Settings) -> Engine:
    """Create an engine for the primary backend configured in settings."""
    if settings.db_backend == "sqlite":
        return build_sqlite_engine(settings)
    return build_snowflake_engine(settings)


def get_sqlite_engine(settings: Settings | None = None) -> Engine:
    """Return the singleton SQLite Engine."""
    if "sqlite" not in _engines:
        _engines["sqlite"] = build_sqlite_engine(settings or get_settings())
    return _engines["sqlite"]


def get_snowflake_engine(settings: Settings | None = None) -> Engine:
    """Return the singleton Snowflake Engine."""
    if "snowflake" not in _engines:
        _engines["snowflake"] = build_snowflake_engine(settings or get_settings())
    return _engines["snowflake"]


def get_engine() -> Engine:
    """Return the singleton Engine for the primary configured backend."""
    settings = get_settings()
    if settings.db_backend == "sqlite":
        return get_sqlite_engine(settings)
    return get_snowflake_engine(settings)


def dispose_engine() -> None:
    """Dispose all singleton Engines and release pooled connections."""
    for engine in _engines.values():
        engine.dispose()
    _engines.clear()
