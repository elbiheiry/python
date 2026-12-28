from typing import Generator

from fastapi import Depends
from sqlalchemy.orm import Session

from database import SessionLocal
from interfaces.user_repository_interface import IUserRepository
from interfaces.user_service_interface import IUserService
from interfaces.post_repository_interface import IPostRepository
from interfaces.post_service_interface import IPostService
from repositories.user_repository import UserRepository
from services.user_service import UserService
from repositories.post_repository import PostRepository
from services.post_service import PostService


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