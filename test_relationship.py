from database import SessionLocal
from models import User
from sqlalchemy import select
from sqlalchemy.orm import selectinload

with SessionLocal() as db:

    statement = (
        select(User)
        .options(selectinload(User.posts))
        .where(User.email == "ahmed@example.com")
    )

    user = db.scalars(statement).first()

    if user is None:
        print("User not found")
    else:
        print(f"User: {user.name}")

        for post in user.posts:
            print(
                f"Post ID: {post.id}, "
                f"Title: {post.title}, "
                f"User ID: {post.user_id}"
            )