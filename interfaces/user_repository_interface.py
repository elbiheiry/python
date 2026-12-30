from typing import Protocol

from interfaces.repository_interface import IRepository
from models.user import User


class IUserRepository(IRepository[User], Protocol):

    def search_users(self, name: str , page: int = 1, page_size: int = 10) -> tuple[list[User], int]:
        ...

    def get_user_with_posts(self, user_id: int) -> User | None:
        ...

    def get_by_email(self, email: str) -> User | None:
        ...