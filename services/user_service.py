from fastapi import HTTPException

from models import user
from repositories import user_repository
from schemas.user import UserCreate, UserUpdate, UserResponse
from models.user import User

def get_users() -> list[User]:
    return  user_repository.get_users()

def create_user(user: UserCreate) -> User:
    return  user_repository.create_user(user)

def search_users(name: str) -> list[User]:
    return  user_repository.search_users(name)

def get_user(user_id: int) -> User | None:
    db_user = user_repository.get_user(user_id)
    if not db_user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    return  user_repository.get_user(user_id)

def update_user(user_id: int, user: UserUpdate) -> User | None:
    db_user = user_repository.get_user(user_id)
    if not db_user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    updated_user = UserResponse(
        id=user_id,
        name=user.name,
        email=user.email,
        age=user.age,
        gender=user.gender
    )

    return  user_repository.update_user(user_id, updated_user)

def delete_user(user_id: int) -> User | None:
    db_user = user_repository.get_user(user_id)
    if not db_user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    return  user_repository.delete_user(user_id)
