from fastapi import APIRouter, HTTPException, Query, status

from app.api.deps import ItemServiceDep
from app.models.item import ItemCreate, ItemRead, ItemUpdate
from app.services.item import ItemNotFoundError

router = APIRouter(prefix="/items", tags=["Items"])


@router.get("", response_model=list[ItemRead], summary="List items")
def list_items(
    service: ItemServiceDep,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
) -> list[ItemRead]:
    """Return a paginated list of items."""
    items = service.list_items(offset=offset, limit=limit)
    return [ItemRead.model_validate(item) for item in items]


@router.post(
    "",
    response_model=ItemRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create item",
)
def create_item(payload: ItemCreate, service: ItemServiceDep) -> ItemRead:
    """Create a new item."""
    return ItemRead.model_validate(service.create_item(payload))


@router.get("/{item_id}", response_model=ItemRead, summary="Get item by ID")
def get_item(item_id: int, service: ItemServiceDep) -> ItemRead:
    """Retrieve a single item by its ID."""
    try:
        return ItemRead.model_validate(service.get_item(item_id))
    except ItemNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.patch("/{item_id}", response_model=ItemRead, summary="Update item")
def update_item(item_id: int, payload: ItemUpdate, service: ItemServiceDep) -> ItemRead:
    """Partially update an existing item."""
    try:
        return ItemRead.model_validate(service.update_item(item_id, payload))
    except ItemNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete item")
def delete_item(item_id: int, service: ItemServiceDep) -> None:
    """Delete an item by its ID."""
    try:
        service.delete_item(item_id)
    except ItemNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
