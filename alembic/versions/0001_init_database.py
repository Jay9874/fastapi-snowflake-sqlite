"""init_database

Revision ID: 0001_init_database
Revises:
Create Date: 2026-12-12 19:44:00

"""

from collections.abc import Sequence
from pathlib import Path

from sqlalchemy.engine import make_url

from alembic import op
from app.core.config import get_settings

# revision identifiers, used by Alembic.
revision: str = "0001_init_database"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    bind = op.get_bind()
    settings = get_settings()

    if bind.dialect.name == "sqlite":
        db_path = make_url(settings.sqlite_url).database
        if db_path and db_path != ":memory:":
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    elif bind.dialect.name == "snowflake" and settings.snowflake_schema:
        op.execute(f'CREATE SCHEMA IF NOT EXISTS "{settings.snowflake_schema}"')


def downgrade() -> None:
    pass
