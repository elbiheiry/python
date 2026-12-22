from fastapi import APIRouter, HTTPException
from schemas.user import UserCreate, UserUpdate, UserResponse
from services import user_service

router = APIRouter()

@router.post(
    "",
    response_model=UserResponse,
    status_code=201
)
def create_user(user: UserCreate):
    return  user_service.create_user(user)

@router.get(
    "",
    response_model=list[UserResponse]
)
def get_users():
    return  user_service.get_users()

@router.get(
    "/search",
    response_model=list[UserResponse]
)
def search_users(name: str):
    return  user_service.search_users(name)

@router.get(
    "/{user_id}",
    response_model=UserResponse
)
def get_user(user_id: int):
    user =  user_service.get_user(user_id)

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return user

@router.delete(
    "/{user_id}",
    status_code=204
)
def delete_user(user_id: int):
    user =  user_service.delete_user(user_id)

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    return None

@router.put(
    "/{user_id}",
    response_model=UserResponse
)
def update_user(user_id: int, user: UserUpdate):
    return  user_service.update_user(user_id, user)
