from typing import TypeVar, Generic
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import Base

T = TypeVar("T", bound=Base)


class GenericRepository(Generic[T]):

    def __init__(self, model: type[T], db: Session):
        self.model = model
        self.db = db

    def get_all(self) -> list[T]:
        statement = select(self.model)
        return list(self.db.scalars(statement).all())

    def get_by_id(self, entity_id: int) -> T | None:
        return self.db.get(self.model, entity_id)

    def create(self, data: dict) -> T:
        entity = self.model(**data)

        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)

        return entity

    def update(self, entity_id: int, data: dict) -> T | None:
        entity = self.get_by_id(entity_id)

        if entity is None:
            return None

        for key, value in data.items():
            setattr(entity, key, value)

        self.db.commit()
        self.db.refresh(entity)

        return entity

    def delete(self, entity_id: int) -> T | None:
        entity = self.get_by_id(entity_id)

        if entity is None:
            return None

        self.db.delete(entity)
        self.db.commit()

        return entity