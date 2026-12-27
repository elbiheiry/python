from typing import Any, Generic, Protocol, TypeVar

T = TypeVar("T")


class IRepository(Protocol, Generic[T]):

    def get_all(self) -> list[T]:
        ...

    def get_by_id(self, entity_id: int) -> T | None:
        ...

    def create(self, data: dict[str, Any]) -> T:
        ...

    def update(self, entity_id: int, data: dict[str, Any]) -> T | None:
        ...

    def delete(self, entity_id: int) -> T | None:
        ...

    def get_user_with_posts(self, user_id: int) -> T | None:
        ...