from typing import Generator

from fastapi import Depends, HTTPException, status
from interfaces.auth_service_interface import IAuthService
from sqlalchemy.orm import Session

from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import InvalidTokenError

from core.security import decode_access_token
from models.user import User

from database import SessionLocal
from interfaces.user_repository_interface import IUserRepository
from interfaces.user_service_interface import IUserService
from interfaces.post_repository_interface import IPostRepository
from interfaces.post_service_interface import IPostService
from repositories.user_repository import UserRepository
from services.user_service import UserService
from repositories.post_repository import PostRepository
from services.post_service import PostService
from services.auth_service import AuthService

bearer_scheme = HTTPBearer(auto_error=False)

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()

def get_user_repository(
    db: Session = Depends(get_db)
) -> IUserRepository:
    return UserRepository(db)

def get_user_service(
    repository: IUserRepository = Depends(get_user_repository)
) -> IUserService:
    return UserService(repository)

def get_post_repository(
    db: Session = Depends(get_db)
) -> IPostRepository:
    return PostRepository(db)


def get_post_service(
    repository: IPostRepository = Depends(get_post_repository),
    user_repository: IUserRepository = Depends(get_user_repository)
) -> IPostService:
    return PostService(repository, user_repository)

def get_auth_service(
    user_repository: IUserRepository = Depends(get_user_repository)
) -> IAuthService:
    return AuthService(user_repository)

def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    repository: IUserRepository = Depends(get_user_repository),
) -> User:

    unauthorized_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise unauthorized_exception

    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload["sub"])

    except (InvalidTokenError, ValueError, TypeError, KeyError):
        raise unauthorized_exception

    user = repository.get_by_id(user_id)

    if user is None:
        raise unauthorized_exception

    return user