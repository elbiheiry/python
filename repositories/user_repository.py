from sqlalchemy import select
from sqlalchemy.orm import Session

from database import SessionLocal
from models.user import User
from schemas.user import UserCreate, UserUpdate
from repositories.generic_repository import GenericRepository

class UserRepository(GenericRepository[User]):

    def __init__(self, db: Session):
        super().__init__(User, db)

    def search_users(self, name: str) -> list[User]:
        statement = select(User).where(
            User.name.ilike(f"%{name}%")
        )

        return list(self.db.scalars(statement).all())


# def get_users() -> list[User]:
#     with SessionLocal() as db:
#         statement = select(User)
#         users = db.scalars(statement).all()

#     return list(users)


# def create_user(user: UserCreate) -> User:
#     new_user = User(
#         name=user.name,
#         email=user.email,
#         age=user.age,
#         gender=user.gender
#     )

#     with SessionLocal() as db:
#         db.add(new_user)
#         db.commit()
#         db.refresh(new_user)

#     return new_user


# def search_users(name: str) -> list[User]:
#     with SessionLocal() as db:
#         statement = select(User).where(User.name.ilike(f"%{name}%"))
#         users = db.scalars(statement).all()

#     return list(users)


# def get_user(user_id: int) -> User | None:
#     with SessionLocal() as db:
#         user = db.get(User, user_id)

#     return user


# def update_user(user_id: int, updated_user: UserUpdate) -> User | None:
#     with SessionLocal() as db:
#         user = db.get(User, user_id)

#         if user is None:
#             return None

#         for key, value in updated_user.model_dump().items():
#             setattr(user, key, value)

#         db.commit()
#         db.refresh(user)

#     return user


# def delete_user(user_id: int) -> User | None:
#     with SessionLocal() as db:
#         user = db.get(User, user_id)

#         if user is None:
#             return None

#         db.delete(user)
#         db.commit()

#     return user
