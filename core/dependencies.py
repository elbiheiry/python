from typing import Generator

from fastapi import Depends
from sqlalchemy.orm import Session

from database import SessionLocal
from interfaces.user_repository_interface import IUserRepository
from interfaces.user_service_interface import IUserService
from models.user import User
from repositories.user_repository import UserRepository
from services.user_service import UserService


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def get_user_repository(
    db: Session = Depends(get_db)
) -> IUserRepository[User]:
    return UserRepository(db)


def get_user_service(
    repository: IUserRepository[User] = Depends(get_user_repository)
) -> IUserService:
    return UserService(repository)
