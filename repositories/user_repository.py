from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from models.user import User
from repositories.generic_repository import GenericRepository


class UserRepository(GenericRepository[User]):

    def __init__(self, db: Session):
        super().__init__(User, db)

    def get_all(
        self,
        page: int = 1,
        page_size: int = 10
    ) -> tuple[list[User], int]:
        statement = (
            select(User)
            .options(selectinload(User.posts))
            .order_by(User.id)
            .offset((page - 1) * page_size)
            .limit(page_size)
        )

        items = list(self.db.scalars(statement).all())
        total_items = self.db.scalar(
            select(func.count()).select_from(User)
        ) or 0

        return items, total_items

    def get_by_email(self, email: str) -> User | None:
        statement = select(User).where(
            func.lower(User.email) == email.lower()
        )

        return self.db.scalars(statement).first()

    def search_users(
        self,
        name: str,
        page: int = 1,
        page_size: int = 10
    ) -> tuple[list[User], int]:
        statement = (
            select(User)
            .where(User.name.ilike(f"%{name}%"))
            .options(selectinload(User.posts))
            .order_by(User.id)
            .offset((page - 1) * page_size)
            .limit(page_size)
        )

        items = list(self.db.scalars(statement).all())
        total_items = self.db.scalar(
            select(func.count())
            .select_from(User)
            .where(User.name.ilike(f"%{name}%"))
        ) or 0

        return items, total_items

    def get_user_with_posts(self, user_id: int) -> User | None:
        statement = (
            select(User)
            .where(User.id == user_id)
            .options(selectinload(User.posts))
        )

        return self.db.scalars(statement).first()
