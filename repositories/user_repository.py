from schemas.user import UserCreate, UserResponse
from sqlalchemy import select
from models.user import User
from database import SessionLocal

# Temporary storage
# users: dict[int, UserResponse] = {}
# next_user_id = 1

async def get_users() -> list[UserResponse]:
    with SessionLocal() as db:
        statement = select(User)
        users = db.scalars(statement).all()

    return list(users)

async def create_user(user: UserCreate) -> UserResponse:
    # global next_user_id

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

async def search_users(name: str) -> list[UserResponse]:
    with SessionLocal() as db:
        statement = select(User).where(User.name.ilike(f"%{name}%"))
        users = db.scalars(statement).all()

    return list(users)

async def get_user(user_id: int) -> UserResponse | None:
    with SessionLocal() as db:
        user = db.get(User, user_id)

    return user

async def update_user(user_id: int, updated_user: UserResponse) -> UserResponse | None:
    with SessionLocal() as db:
        user = db.get(User, user_id)
        if not user:
            return None
        for key, value in updated_user.dict().items():
            setattr(user, key, value)
        db.commit()
        db.refresh(user)

    return user

async def delete_user(user_id: int) -> UserResponse | None:
    with SessionLocal() as db:
        user = db.get(User, user_id)
        if not user:
            return None
        db.delete(user)
        db.commit()

    return user
