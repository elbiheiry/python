from fastapi import HTTPException

from repositories import user_repository
from schemas.user import UserCreate, UserResponse

async def get_users() -> list[UserResponse]:
    return await user_repository.get_users()

async def create_user(user: UserCreate) -> UserResponse:
    return await user_repository.create_user(user)

async def search_users(name: str) -> list[UserResponse]:
    return await user_repository.search_users(name)

async def get_user(user_id: int) -> UserResponse | None:
    return await user_repository.get_user(user_id)

async def update_user(user_id: int, user: UserCreate) -> UserResponse | None:
    existing_user = await get_user(user_id)
    if existing_user is None:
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

    return await user_repository.update_user(user_id, updated_user)

async def delete_user(user_id: int) -> UserResponse | None:
    return await user_repository.delete_user(user_id)
