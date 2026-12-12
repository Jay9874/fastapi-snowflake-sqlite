from sqlmodel import Session, select

from app.models.item import Item
from app.repositories.base import BaseRepository


class ItemRepository(BaseRepository[Item]):
    """Repository for Item persistence operations."""

    def __init__(self, session: Session) -> None:
        super().__init__(Item, session)

    def get_by_name(self, name: str) -> Item | None:
        """Fetch an Item by exact name."""
        stmt = select(Item).where(Item.name == name)
        return self.session.exec(stmt).first()
