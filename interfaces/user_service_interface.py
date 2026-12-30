from typing import Protocol

from models.user import User
from schemas.user import UserCreate, UserUpdate
from schemas.common import PaginatedResponse

class IUserService(Protocol):

    def get_users(self , page: int = 1, page_size: int = 10) -> PaginatedResponse[User]:
        ...

    def create_user(self, user: UserCreate) -> User:
        ...

    def search_users(self, name: str , page: int = 1, page_size: int = 10) -> PaginatedResponse[User]:
        ...

    def get_user(self, user_id: int) -> User:
        ...

    def update_user(self, user_id: int, user: UserUpdate) -> User:
        ...

    def delete_user(self, user_id: int) -> User:
        ...

    def get_user_with_posts(self, user_id: int) -> User:
        ...