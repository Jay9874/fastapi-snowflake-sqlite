from app.db.base import utc_now
from app.models.item import Item, ItemCreate, ItemUpdate
from app.repositories.item import ItemRepository


class ItemNotFoundError(Exception):
    """Raised when an Item cannot be found."""

    def __init__(self, item_id: int) -> None:
        self.item_id = item_id
        super().__init__(f"Item with id={item_id} not found")


class ItemService:
    """Business logic layer for Items."""

    def __init__(self, repository: ItemRepository) -> None:
        self.repository = repository

    def list_items(self, *, offset: int = 0, limit: int = 100) -> list[Item]:
        return self.repository.list(offset=offset, limit=limit)

    def get_item(self, item_id: int) -> Item:
        item = self.repository.get(item_id)
        if item is None:
            raise ItemNotFoundError(item_id)
        return item

    def create_item(self, payload: ItemCreate) -> Item:
        item = Item.model_validate(payload)
        return self.repository.create(item)

    def update_item(self, item_id: int, payload: ItemUpdate) -> Item:
        item = self.get_item(item_id)
        updates = payload.model_dump(exclude_unset=True)
        if updates:
            updates["updated_at"] = utc_now()
        return self.repository.update(item, updates)

    def delete_item(self, item_id: int) -> None:
        item = self.get_item(item_id)
        self.repository.delete(item)
