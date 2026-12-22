from fastapi import HTTPException

from schemas.user import UserCreate, UserResponse
from sqlalchemy import select
from models.user import User
from database import SessionLocal

# Temporary storage
# users: dict[int, UserResponse] = {}
# next_user_id = 1

def get_users() -> list[User]:
    with SessionLocal() as db:
        statement = select(User)
        users = db.scalars(statement).all()

    return list(users)

def create_user(user: UserCreate) -> User:

    new_user = User(
        # id=next_user_id,
        name=user.name,
        email=user.email,
        age=user.age,
        gender=user.gender
    )

    with SessionLocal() as db:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

    # next_user_id += 1

    return new_user

def search_users(name: str) -> list[User]:
    with SessionLocal() as db:
        statement = select(User).where(User.name.ilike(f"%{name}%"))
        users = db.scalars(statement).all()

    return list(users)

def get_user(user_id: int) -> User | None:
    with SessionLocal() as db:
        user = db.get(User, user_id)

    return user

def update_user(user_id: int, updated_user: UserCreate) -> User | None:
    
    with SessionLocal() as db:
        user = db.get(User, user_id)
        if not user:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )
        for key, value in updated_user.model_dump(exclude={"id"}).items():
            setattr(user, key, value)
        db.commit()
        db.refresh(user)

    return user

def delete_user(user_id: int) -> User | None:
    with SessionLocal() as db:
        user = db.get(User, user_id)
        if not user:
            return None
        db.delete(user)
        db.commit()

    return user
