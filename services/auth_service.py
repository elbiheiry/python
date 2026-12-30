from fastapi import HTTPException, status

from core.security import verify_password, create_access_token
from interfaces.auth_service_interface import IAuthService
from interfaces.user_repository_interface import IUserRepository
from schemas.user import UserLogin


class AuthService(IAuthService):

    def __init__(self, user_repository: IUserRepository):
        self.user_repository = user_repository

    def login(self, credentials: UserLogin) -> dict:
        user = self.user_repository.get_by_email(credentials.email)

        if not user or not user.password_hash:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
            )

        if not verify_password(credentials.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
            )

        access_token = create_access_token(user.id)

        return {
            "access_token": access_token,
            "token_type": "bearer",
        }