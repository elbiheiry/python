from fastapi import HTTPException
from interfaces.post_repository_interface import IPostRepository
from interfaces.post_service_interface import IPostService
from models.post import Post
from schemas.post import PostCreate, PostUpdate


class PostService(IPostService):

    def __init__(self, repository: IPostRepository):
        self.repository = repository

    def get_posts(self) -> list[Post]:
        return self.repository.get_all()

    def create_post(self, post: PostCreate) -> Post:
        return self.repository.create(post.model_dump())

    def search_posts(self, title: str) -> list[Post]:
        return self.repository.search_posts(title)

    def get_post(self, post_id: int) -> Post:
        post = self.repository.get_by_id(post_id)

        if post is None:
            raise HTTPException(
                status_code=404,
                detail="Post not found"
            )

        return post

    def get_post_with_author(self, post_id: int) -> Post:
        post = self.repository.get_post_with_author(post_id)

        if post is None:
            raise HTTPException(
                status_code=404,
                detail="Post not found"
            )

        return post

    def update_post(self, post_id: int, post: PostUpdate) -> Post:
        updated_post = self.repository.update(
            post_id,
            post.model_dump(exclude_unset=True)
        )

        if updated_post is None:
            raise HTTPException(
                status_code=404,
                detail="Post not found"
            )

        return updated_post

    def delete_post(self, post_id: int) -> Post:
        deleted_post = self.repository.delete(post_id)

        if deleted_post is None:
            raise HTTPException(
                status_code=404,
                detail="Post not found"
            )

        return deleted_post
