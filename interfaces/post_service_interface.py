from typing import Protocol
from models.post import Post
from models.user import User
from schemas.common import PaginatedResponse
from schemas.post import PostCreate, PostUpdate


class IPostService(Protocol):
    def get_posts(self , page: int = 1, page_size: int = 10) -> PaginatedResponse[Post]:
        ...

    def create_post(self, post: PostCreate , current_user: User) -> Post:
        ...

    def search_posts(self, title: str , page: int = 1, page_size: int = 10) -> PaginatedResponse[Post]:
        ...

    def get_post(self, post_id: int) -> Post:
        ...

    def update_post(self, post_id: int, post: PostUpdate , current_user: User) -> Post:
        ...

    def delete_post(self, post_id: int , current_user: User) -> Post:
        ...

    def get_post_with_author(self, post_id: int) -> Post:
        ...
