import logging
from typing import Any

from alembic.ddl.impl import DefaultImpl

logger = logging.getLogger(__name__)


class SnowflakeImpl(DefaultImpl):
    """Alembic DDL implementation for Snowflake.

    Snowflake auto-commits DDL statements and does not support standard
    secondary B-tree indexes (`CREATE INDEX` / `DROP INDEX` fail on standard
    tables). Registering this implementation lets the exact same Alembic
    migration scripts generated on SQLite run cleanly against Snowflake.
    """

    __dialect__ = "snowflake"
    transactional_ddl = False

    def create_index(self, index: Any, **kw: Any) -> None:
        logger.info(
            "Skipping CREATE INDEX %s on Snowflake (standard tables do not support indexes).",
            index.name,
        )

    def drop_index(self, index: Any, **kw: Any) -> None:
        logger.info(
            "Skipping DROP INDEX %s on Snowflake (standard tables do not support indexes).",
            index.name,
        )
