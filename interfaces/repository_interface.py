from typing import Protocol, TypeVar, Generic

T = TypeVar("T")

class IRepository(Protocol, Generic[T]):

    def get_all(self) -> list[T]:
        ...

    def get_by_id(self, id: int) -> T:
        ...

    def create(self, entity: T) -> T:
        ...

    def update(self, id: int, entity: T) -> T:
        ...

    def delete(self, id: int) -> None:
        ...