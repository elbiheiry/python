from fastapi import HTTPException

from interfaces.post_repository_interface import IPostRepository
from interfaces.post_service_interface import IPostService
from interfaces.user_repository_interface import IUserRepository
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

    def create_post(self, post: PostCreate) -> Post:
        user = self.user_repository.get_by_id(post.user_id)
        if user is None:
            raise HTTPException(status_code=404, detail="User not found")

        return self.repository.create(post.model_dump())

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

    def update_post(self, post_id: int, post: PostUpdate) -> Post:
        update_data = post.model_dump(exclude_unset=True)

        if not update_data:
            raise HTTPException(
                status_code=422,
                detail="At least one field must be provided",
            )

        if "user_id" in update_data:
            if update_data["user_id"] is None:
                raise HTTPException(
                    status_code=422,
                    detail="user_id cannot be null",
                )

            user = self.user_repository.get_by_id(update_data["user_id"])
            if user is None:
                raise HTTPException(status_code=404, detail="User not found")

        updated_post = self.repository.update(post_id, update_data)
        if updated_post is None:
            raise HTTPException(status_code=404, detail="Post not found")

        return updated_post

    def delete_post(self, post_id: int) -> Post:
        deleted_post = self.repository.delete(post_id)
        if deleted_post is None:
            raise HTTPException(status_code=404, detail="Post not found")

        return deleted_post
