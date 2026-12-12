from datetime import datetime

from sqlalchemy import Column, Integer, Sequence
from sqlmodel import Field, SQLModel

from app.db.base import TimestampMixin


class ItemBase(SQLModel):
    """Shared Item attributes across schemas and table."""

    name: str = Field(min_length=1, max_length=120, index=True)
    description: str | None = Field(default=None, max_length=500)
    price: float = Field(default=0.0, ge=0.0)
    is_active: bool = Field(default=True)


class Item(ItemBase, TimestampMixin, table=True):
    """Database table model compatible with both SQLite and Snowflake."""

    __tablename__ = "items"

    id: int | None = Field(
        default=None,
        sa_column=Column(
            Integer,
            Sequence("items_id_seq", optional=True),
            primary_key=True,
        ),
    )


class ItemCreate(ItemBase):
    """Request payload for creating an Item."""


class ItemUpdate(SQLModel):
    """Request payload for partially updating an Item."""

    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    price: float | None = Field(default=None, ge=0.0)
    is_active: bool | None = None


class ItemRead(ItemBase):
    """Response schema for an Item."""

    id: int
    created_at: datetime
    updated_at: datetime
