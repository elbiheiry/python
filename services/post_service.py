from fastapi import HTTPException

from interfaces.post_repository_interface import IPostRepository
from interfaces.post_service_interface import IPostService
from interfaces.user_repository_interface import IUserRepository
from models.user import User
from models.post import Post
from schemas.post import PostCreate, PostUpdate
from schemas.common import PaginatedResponse
from utilities.pagination import build_paginated_response


class PostService(IPostService):
    def __init__(
        self,
        repository: IPostRepository,
        user_repository: IUserRepository,
    ):
        self.repository = repository
        self.user_repository = user_repository

    def get_posts(self, page: int = 1, page_size: int = 10) -> PaginatedResponse[Post]:
        data, total = self.repository.get_all(page, page_size)

        return build_paginated_response(
            data, total, page, page_size
        )

    def create_post(self, post: PostCreate , current_user: User) -> Post:
        post_data = post.model_dump()
        post_data["user_id"] = current_user.id

        return self.repository.create(post_data)

    def search_posts(self, title: str, page: int = 1, page_size: int = 10) -> PaginatedResponse[Post]:
        data, total = self.repository.search_posts(title, page, page_size)

        return build_paginated_response(
            data, total, page, page_size
        )

    def get_post(self, post_id: int) -> Post:
        post = self.repository.get_by_id(post_id)
        if post is None:
            raise HTTPException(status_code=404, detail="Post not found")

        return post

    def get_post_with_author(self, post_id: int) -> Post:
        post = self.repository.get_post_with_author(post_id)
        if post is None:
            raise HTTPException(status_code=404, detail="Post not found")

        return post

    def update_post(self, post_id: int, post: PostUpdate , current_user: User) -> Post:
        existing_post = self.repository.get_by_id(post_id)

        if existing_post is None:
            raise HTTPException(status_code=404, detail="Post not found")

        if existing_post.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="You cannot modify this post")

        update_data = post.model_dump(exclude_unset=True)

        if not update_data:
            raise HTTPException(
                status_code=422,
                detail="At least one field must be provided",
            )

        updated_post = self.repository.update(post_id, update_data)

        return updated_post

    def delete_post(self, post_id: int, current_user: User) -> Post:
        existing_post = self.repository.get_by_id(post_id)

        if existing_post is None:
            raise HTTPException(status_code=404, detail="Post not found")

        if existing_post.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="You cannot delete this post")

        return self.repository.delete(post_id)
