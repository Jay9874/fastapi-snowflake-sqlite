from typing import Annotated

from fastapi import Depends
from sqlmodel import Session

from app.core.config import Settings, get_settings
from app.db.session import get_session, get_snowflake_session, get_sqlite_session
from app.repositories.item import ItemRepository
from app.services.item import ItemService

SettingsDep = Annotated[Settings, Depends(get_settings)]
SessionDep = Annotated[Session, Depends(get_session)]
SqliteSessionDep = Annotated[Session, Depends(get_sqlite_session)]
SnowflakeSessionDep = Annotated[Session, Depends(get_snowflake_session)]


def get_item_service(session: SessionDep) -> ItemService:
    """Provide an ItemService wired to the primary request session."""
    return ItemService(ItemRepository(session))


def get_sqlite_item_service(session: SqliteSessionDep) -> ItemService:
    """Provide an ItemService wired explicitly to local SQLite."""
    return ItemService(ItemRepository(session))


def get_snowflake_item_service(session: SnowflakeSessionDep) -> ItemService:
    """Provide an ItemService wired explicitly to Snowflake."""
    return ItemService(ItemRepository(session))


ItemServiceDep = Annotated[ItemService, Depends(get_item_service)]
SqliteItemServiceDep = Annotated[ItemService, Depends(get_sqlite_item_service)]
SnowflakeItemServiceDep = Annotated[ItemService, Depends(get_snowflake_item_service)]
