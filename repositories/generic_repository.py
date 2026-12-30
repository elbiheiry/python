from typing import Any, Generic, TypeVar

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from database import Base

T = TypeVar("T", bound=Base)


class GenericRepository(Generic[T]):

    def __init__(self, model: type[T], db: Session):
        self.model = model
        self.db = db

    def get_all(self , page: int = 1, page_size: int = 10) -> tuple[list[T], int]:
        statement = select(self.model).order_by(self.model.id).offset((page - 1) * page_size).limit(page_size)
        total_items = self.db.scalar(select(func.count()).select_from(self.model)) or 0

        items = list(self.db.scalars(statement).all())
        return items , total_items

    def get_by_id(self, entity_id: int) -> T | None:
        return self.db.get(self.model, entity_id)

    def create(self, data: dict[str, Any]) -> T:
        entity = self.model(**data)

        try:
            self.db.add(entity)
            self.db.commit()
            self.db.refresh(entity)
        except Exception:
            self.db.rollback()
            raise

        return entity

    def update(
        self,
        entity_id: int,
        data: dict[str, Any]
    ) -> T | None:
        entity = self.get_by_id(entity_id)

        if entity is None:
            return None

        try:
            for key, value in data.items():
                setattr(entity, key, value)

            self.db.commit()
            self.db.refresh(entity)
        except Exception:
            self.db.rollback()
            raise

        return entity

    def delete(self, entity_id: int) -> T | None:
        entity = self.get_by_id(entity_id)

        if entity is None:
            return None

        try:
            self.db.delete(entity)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

        return entity
