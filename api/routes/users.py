from fastapi import APIRouter, Depends, Query
from core.dependencies import get_current_user
from models.user import User
from schemas.common import PaginatedResponse
from core.dependencies import get_user_service
from interfaces.user_service_interface import IUserService

from schemas.user import UserCreate, UserUpdate, UserResponse


router = APIRouter()


@router.post("", response_model=UserResponse, status_code=201)
def create_user(
    user: UserCreate,
    service: IUserService = Depends(get_user_service)
):
    return service.create_user(user)


@router.get("", response_model=PaginatedResponse[UserResponse])
def get_users(
    current_user: User = Depends(get_current_user),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    service: IUserService = Depends(get_user_service)
):
    return service.get_users(page=page, page_size=page_size)


@router.get("/search", response_model=PaginatedResponse[UserResponse])
def search_users(
    name: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    service: IUserService = Depends(get_user_service)
):
    return service.search_users(name, page=page, page_size=page_size)


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    service: IUserService = Depends(get_user_service)
):
    return service.get_user(user_id)

@router.get("/{user_id}/posts", response_model=UserResponse)
def get_user_with_posts(
    user_id: int,
    service: IUserService = Depends(get_user_service)
):
    return service.get_user_with_posts(user_id)


@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user: UserUpdate,
    service: IUserService = Depends(get_user_service)
):
    return service.update_user(user_id, user)


@router.delete("/{user_id}", status_code=204)
def delete_user(
    user_id: int,
    service: IUserService = Depends(get_user_service)
):
    service.delete_user(user_id)
    return None