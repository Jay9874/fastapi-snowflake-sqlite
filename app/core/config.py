from functools import lru_cache
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from snowflake.sqlalchemy import URL as snowflake_url


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Application
    app_name: str = "FastAPI Snowflake/SQLite Service"
    app_env: Literal["local", "staging", "production"] = "local"
    debug: bool = False
    log_level: str = "INFO"
    api_v1_prefix: str = "/api/v1"
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    # Database selector
    db_backend: Literal["sqlite", "snowflake"] = "sqlite"

    # SQLite
    sqlite_url: str = "sqlite:///./data/app.db"

    # Snowflake
    snowflake_account: str | None = None
    snowflake_user: str | None = None
    snowflake_password: str | None = None
    snowflake_private_key_path: str | None = None
    snowflake_private_key_passphrase: str | None = None
    snowflake_database: str | None = None
    snowflake_schema: str = "PUBLIC"
    snowflake_warehouse: str | None = None
    snowflake_role: str | None = None

    # Pool / SQLAlchemy behavior
    db_pool_size: int = Field(default=5, ge=1)
    db_max_overflow: int = Field(default=10, ge=0)
    db_pool_recycle: int = Field(default=1800, ge=60)
    db_echo: bool = False

    @model_validator(mode="after")
    def validate_database_config(self) -> Settings:
        """Ensure required credentials exist for the selected database backend."""
        if self.db_backend == "snowflake":
            missing = [
                name
                for name, val in (
                    ("SNOWFLAKE_ACCOUNT", self.snowflake_account),
                    ("SNOWFLAKE_USER", self.snowflake_user),
                    ("SNOWFLAKE_DATABASE", self.snowflake_database),
                    ("SNOWFLAKE_WAREHOUSE", self.snowflake_warehouse),
                )
                if not val
            ]
            if not self.snowflake_password and not self.snowflake_private_key_path:
                missing.append("SNOWFLAKE_PASSWORD or SNOWFLAKE_PRIVATE_KEY_PATH")
            if missing:
                raise ValueError(
                    f"Missing required Snowflake settings: {', '.join(missing)}"
                )
        return self

    @property
    def has_snowflake_config(self) -> bool:
        """Return True when minimum Snowflake credentials are present."""
        return bool(
            self.snowflake_account
            and self.snowflake_user
            and self.snowflake_database
            and self.snowflake_warehouse
            and (self.snowflake_password or self.snowflake_private_key_path)
        )

    @property
    def snowflake_database_url(self) -> str | None:
        """Build the Snowflake SQLAlchemy URL if configured, else None."""
        if not self.has_snowflake_config:
            return None

        params: dict[str, str] = {
            "account": self.snowflake_account or "",
            "user": self.snowflake_user or "",
            "database": self.snowflake_database or "",
            "schema": self.snowflake_schema,
            "warehouse": self.snowflake_warehouse or "",
        }
        if self.snowflake_password:
            params["password"] = self.snowflake_password
        if self.snowflake_role:
            params["role"] = self.snowflake_role

        return str(snowflake_url(**params))

    @property
    def database_url(self) -> str:
        """Build the SQLAlchemy connection URL for the active primary backend."""
        if self.db_backend == "sqlite":
            return self.sqlite_url
        return self.snowflake_database_url or ""


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
