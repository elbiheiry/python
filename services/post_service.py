from fastapi import HTTPException
from interfaces.post_repository_interface import IPostRepository
from interfaces.user_repository_interface import IUserRepository
from interfaces.post_service_interface import IPostService
from models.post import Post
from schemas.post import PostCreate, PostUpdate


class PostService(IPostService):

    def __init__(self, repository: IPostRepository , user_repository: IUserRepository):
        self.repository = repository
        self.user_repository = user_repository
    def get_posts(self) -> list[Post]:
        return self.repository.get_all()

    def create_post(self, post: PostCreate) -> Post:
        user = self.user_repository.get_by_id(post.user_id)
        if user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )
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
        if post.user_id is not None:
            user = self.user_repository.get_by_id(post.user_id)
            if user is None:
                raise HTTPException(
                    status_code=404,
                    detail="User not found"
                )
        
        updated_post = self.repository.update(
            post_id,
            post.model_dump(exclude_unset=True)
        )

        if updated_post is None:
            raise HTTPException(
                status_code=404,
                detail="Post not found"
            )

        if post.user_id is None :
            post.user_id = updated_post.user_id

        return updated_post

    def delete_post(self, post_id: int) -> None:
        deleted_post = self.repository.delete(post_id)

        if deleted_post is None:
            raise HTTPException(
                status_code=404,
                detail="Post not found"
            )

        return deleted_post
