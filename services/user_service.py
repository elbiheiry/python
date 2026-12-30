from fastapi import HTTPException
from interfaces.user_repository_interface import IUserRepository
from interfaces.user_service_interface import IUserService
from models.user import User
from schemas.user import UserCreate, UserUpdate
from schemas.common import PaginatedResponse
from utilities.pagination import build_paginated_response
from core.security import hash_password

class UserService(IUserService):

    def __init__(self, repository: IUserRepository):
        self.repository = repository

    def get_users(self , page: int = 1, page_size: int = 10) -> PaginatedResponse[User]:
        data, total = self.repository.get_all(page=page, page_size=page_size)

        return build_paginated_response(
            data, total, page, page_size
        )

    def create_user(self, user: UserCreate) -> User:
        user_data = user.model_dump()
        user_data["password_hash"] = hash_password(user_data.pop("password"))
        return self.repository.create(user_data)

    def search_users(self, name: str , page: int = 1, page_size: int = 10) -> PaginatedResponse[User]:
        data, total = self.repository.search_users(name, page=page, page_size=page_size)

        return build_paginated_response(
            data, total, page, page_size
        )

    def get_user(self, user_id: int) -> User:
        user = self.repository.get_by_id(user_id)

        if user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        return user

    def get_user_with_posts(self, user_id: int) -> User:
        user = self.repository.get_user_with_posts(user_id)

        if user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        return user

    def update_user(self, user_id: int, user: UserUpdate) -> User:
        updated_user = self.repository.update(
            user_id,
            user.model_dump(exclude_unset=True)
        )

        if updated_user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        return updated_user

    def delete_user(self, user_id: int) -> User:
        deleted_user = self.repository.delete(user_id)

        if deleted_user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        return deleted_user
