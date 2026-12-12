"""add_items_sequence

Revision ID: 0002_add_items_sequence
Revises: 5356a6813c10
Create Date: 2026-12-12 20:07:00

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0002_add_items_sequence"
down_revision: str | Sequence[str] | None = "5356a6813c10"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "snowflake":
        op.execute("CREATE SEQUENCE IF NOT EXISTS items_id_seq START = 1 INCREMENT = 1")


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "snowflake":
        op.execute("DROP SEQUENCE IF EXISTS items_id_seq")
