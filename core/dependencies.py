from typing import Generator

from fastapi import Depends
from sqlalchemy.orm import Session

from database import SessionLocal
from repositories.user_repository import UserRepository
from services.user_service import UserService


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def get_user_repository(db: Session = Depends(get_db)):
    return UserRepository(db)


def get_user_service(
    repository = Depends(get_user_repository)
):
    return UserService(repository)