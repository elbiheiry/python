from typing import Protocol

from interfaces.repository_interface import IRepository
from models.user import User


class IUserRepository(IRepository[User], Protocol):

    def search_users(self, name: str) -> list[User]:
        ...

    def get_user_with_posts(self, user_id: int) -> User | None:
        ...