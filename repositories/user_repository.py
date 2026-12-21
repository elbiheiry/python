from schemas.user import UserCreate, UserResponse

# Temporary storage
users: dict[int, UserResponse] = {}
next_user_id = 1

async def get_users() -> list[UserResponse]:
    return list(users.values())

async def create_user(user: UserCreate) -> UserResponse:
    global next_user_id

    new_user = UserResponse(
        id=next_user_id,
        name=user.name,
        email=user.email,
        age=user.age,
        gender=user.gender
    )

    users[next_user_id] = new_user
    next_user_id += 1

    return new_user

async def search_users(name: str) -> list[UserResponse]:
    return [user for user in users.values() if name.lower() in user.name.lower()]

async def get_user(user_id: int) -> UserResponse | None:
    return users.get(user_id)

async def update_user(user_id: int, updated_user: UserResponse) -> UserResponse | None:
    if user_id not in users:
        return None
    users[user_id] = updated_user
    return updated_user

async def delete_user(user_id: int) -> UserResponse | None:
    return users.pop(user_id, None)
