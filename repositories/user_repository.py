from sqlalchemy import select
from sqlalchemy.orm import Session

from models.user import User
from repositories.generic_repository import GenericRepository


class UserRepository(GenericRepository[User]):

    def __init__(self, db: Session):
        super().__init__(User, db)

    def search_users(self, name: str) -> list[User]:
        statement = select(User).where(
            User.name.ilike(f"%{name}%")
        )

        return list(self.db.scalars(statement).all())
