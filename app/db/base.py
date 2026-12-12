from datetime import UTC, datetime

from sqlalchemy import DateTime, TypeDecorator
from sqlmodel import Field, SQLModel


def utc_now() -> datetime:
    """Return the current timezone-aware UTC datetime."""
    return datetime.now(UTC)


class UTCDateTime(TypeDecorator[datetime]):
    """Dialect-agnostic UTC datetime type for SQLite and Snowflake.

    SQLite strips timezone info on read; Snowflake may return naive or aware
    timestamps depending on session parameters. This decorator normalizes
    all values to timezone-aware UTC datetimes.
    """

    impl = DateTime(timezone=True)
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect: object) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value.astimezone(UTC)

    def process_result_value(self, value: datetime | None, dialect: object) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value.astimezone(UTC)


class TimestampMixin(SQLModel):
    """Reusable created_at / updated_at columns for SQLModel table classes."""

    created_at: datetime = Field(
        default_factory=utc_now,
        sa_type=UTCDateTime(),
        nullable=False,
    )
    updated_at: datetime = Field(
        default_factory=utc_now,
        sa_type=UTCDateTime(),
        sa_column_kwargs={"onupdate": utc_now},
        nullable=False,
    )
