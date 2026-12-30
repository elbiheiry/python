from typing import Protocol

from interfaces.repository_interface import IRepository
from models.post import Post


class IPostRepository(IRepository[Post], Protocol):

    def search_posts(self, title: str , page: int = 1, page_size: int = 10) -> tuple[list[Post], int]:
        ...

    def get_post_with_author(self, post_id: int) -> Post | None:
        ...