from fastapi import HTTPException

from models.user import User
from repositories import user_repository
from schemas.user import UserCreate, UserUpdate


def get_users() -> list[User]:
    return user_repository.get_users()


def create_user(user: UserCreate) -> User:
    return user_repository.create_user(user)


def search_users(name: str) -> list[User]:
    return user_repository.search_users(name)


def get_user(user_id: int) -> User:
    db_user = user_repository.get_user(user_id)

    if db_user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return db_user


def update_user(user_id: int, user: UserUpdate) -> User:
    db_user = user_repository.update_user(user_id, user)

    if db_user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return db_user


def delete_user(user_id: int) -> User:
    db_user = user_repository.delete_user(user_id)

    if db_user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return db_user
