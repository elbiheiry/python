from database import SessionLocal
from models import User, Post
from sqlalchemy import select
from sqlalchemy.orm import selectinload, joinedload


# Create sample data safely
with SessionLocal() as db:
    for i in range(1, 11):
        email = f"nplus1_user_{i}@example.com"

        user = db.scalars(
            select(User).where(User.email == email)
        ).first()

        if user is None:
            user = User(
                name=f"Test User {i}",
                email=email,
                age=25,
                gender="male"
            )

            user.posts.append(
                Post(
                    title=f"Post by User {i}",
                    content=f"Content for User {i}"
                )
            )

            db.add(user)

    db.commit()


# Test Lazy Loading
print("\n========== LAZY LOADING ==========")

with SessionLocal() as db:
    users = db.scalars(
        select(User).where(User.email.like("nplus1_user_%"))
    ).all()

    for user in users:
        print(user.name, len(user.posts))


# Test Eager Loading
print("\n========== SELECTINLOAD ==========")

with SessionLocal() as db:
    users = db.scalars(
        select(User)
        .options(selectinload(User.posts))
        .where(User.email.like("nplus1_user_%"))
    ).all()

    for user in users:
        print(user.name, len(user.posts))

# Test Joined Loading
print("\n========== JOINEDLOAD ==========")

with SessionLocal() as db:
    users = db.scalars(
        select(User)
        .options(joinedload(User.posts))
        .where(User.email.like("nplus1_user_%"))
    ).unique().all()

    for user in users:
        print(user.name, len(user.posts))