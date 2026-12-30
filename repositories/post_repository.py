from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from models.post import Post
from repositories.generic_repository import GenericRepository


class PostRepository(GenericRepository[Post]):
    def __init__(self, db: Session):
        super().__init__(Post, db)

    def get_all(self , page: int = 1, page_size: int = 10) -> list[Post]:
        statement = select(Post).options(selectinload(Post.user)).order_by(Post.id).offset((page - 1) * page_size).limit(page_size)
        return list(self.db.scalars(statement).all())

    def search_posts(self, title: str , page: int = 1, page_size: int = 10) -> list[Post]:
        statement = (
            select(Post)
            .where(Post.title.ilike(f"%{title}%"))
            .options(selectinload(Post.user))
        )
        statement = statement.order_by(Post.id).offset((page - 1) * page_size).limit(page_size)
        return list(self.db.scalars(statement).all())

    def get_post_with_author(self, post_id: int) -> Post | None:
        statement = (
            select(Post)
            .where(Post.id == post_id)
            .options(selectinload(Post.user))
        )
        return self.db.scalars(statement).first()
