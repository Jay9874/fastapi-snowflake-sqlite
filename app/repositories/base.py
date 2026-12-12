from typing import Any

from sqlmodel import Session, SQLModel, select


class BaseRepository[ModelT: SQLModel]:
    """Generic CRUD repository for SQLModel table models."""

    def __init__(self, model: type[ModelT], session: Session) -> None:
        self.model = model
        self.session = session

    def get(self, entity_id: Any) -> ModelT | None:
        """Fetch a single record by primary key."""
        return self.session.get(self.model, entity_id)

    def list(self, *, offset: int = 0, limit: int = 100) -> list[ModelT]:
        """Return a paginated list of records."""
        stmt = select(self.model).offset(offset).limit(limit)
        return list(self.session.exec(stmt).all())

    def create(self, entity: ModelT) -> ModelT:
        """Persist a new record and refresh generated fields."""
        self.session.add(entity)
        self.session.commit()
        self.session.refresh(entity)
        return entity

    def update(self, entity: ModelT, updates: dict[str, Any]) -> ModelT:
        """Apply partial field updates to an existing record."""
        for key, value in updates.items():
            setattr(entity, key, value)
        self.session.add(entity)
        self.session.commit()
        self.session.refresh(entity)
        return entity

    def delete(self, entity: ModelT) -> None:
        """Delete a record from the database."""
        self.session.delete(entity)
        self.session.commit()
