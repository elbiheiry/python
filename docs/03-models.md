# 03 — Database Models (`models/`)

Source files:
- [models/__init__.py](../models/__init__.py)
- [models/user.py](../models/user.py)
- [models/post.py](../models/post.py)

**Models** represent actual PostgreSQL tables in Python using **SQLAlchemy 2.0** (similar to **Eloquent Models** in Laravel).

---

## 1. Model vs Schema

| | **Model** (`models/`) | **Schema** (`schemas/`) |
|---|---|---|
| Library | SQLAlchemy | Pydantic |
| Purpose | Defines a **PostgreSQL table** | Defines **JSON request/response** shapes |
| Examples | `User`, `Post` | `UserCreate`, `UserUpdate`, `UserResponse` |
| Contains | Columns, keys, constraints, relationships | Validation rules, exposed API fields |

---

## 2. `models/__init__.py`

```python
from models.user import User
from models.post import Post
```

- Ensures that importing anything from the `models` package (even `from models import user` inside `migrations/env.py`) loads **both** `User` and `Post` so both tables are registered on `Base.metadata`.
- If a model is not imported before running `alembic revision --autogenerate`, Alembic will not see it.

---

## 3. `User` Model (`models/user.py`)

```python
class User(Base):
    __tablename__ = "users"
```

### Columns

| Column | Python Type | PostgreSQL Type | Constraints | Notes |
|---|---|---|---|---|
| `id` | `Mapped[int]` | `INTEGER` | `PRIMARY KEY`, `Identity(always=True)` | PostgreSQL standard `GENERATED ALWAYS AS IDENTITY` |
| `name` | `Mapped[str]` | `VARCHAR(100)` | `NOT NULL` | User's name |
| `email` | `Mapped[str]` | `VARCHAR(255)` | `UNIQUE`, `NOT NULL` | Duplicate emails rejected by DB |
| `age` | `Mapped[int]` | `INTEGER` | `NOT NULL` | User's age |
| `gender` | `Mapped[str]` | `VARCHAR(10)` | `NOT NULL` | `"male"` or `"female"` (validated in Pydantic) |
| `phone` | `Mapped[str \| None]` | `VARCHAR(20)` | `NULLABLE` | Added in migration #2, optional |

> **Why `Identity(always=True)`?**
> It is the modern SQL-standard auto-increment mechanism in PostgreSQL (preferred over legacy `SERIAL`). It guarantees the database always generates the primary key and prevents accidental manual inserts.

> **Why `Mapped[...]` + `mapped_column(...)`?**
> This is the SQLAlchemy 2.0 typing style. It gives full static type checking and IDE autocomplete, replacing the older untyped `Column(...)` syntax.

### Relationship to `Post`

```python
posts: Mapped[list["Post"]] = relationship(
    back_populates="user",
    cascade="all, delete-orphan"
)
```

- **One-to-Many**: one `User` can own many `Post` records (`list["Post"]`).
- `"Post"` is quoted (forward reference) to avoid circular imports between `user.py` and `post.py`.
- `back_populates="user"` links both sides (`user.posts` and `post.user`).
- `cascade="all, delete-orphan"`: at the ORM level, deleting a `User` deletes its `Post` rows, and removing a `Post` from `user.posts` deletes the orphaned row.

---

## 4. `Post` Model (`models/post.py`)

```python
class Post(Base):
    __tablename__ = "posts"
```

### Columns

| Column | Python Type | PostgreSQL Type | Constraints | Notes |
|---|---|---|---|---|
| `id` | `Mapped[int]` | `INTEGER` | `PRIMARY KEY`, `Identity(always=True)` | Auto-generated primary key |
| `title` | `Mapped[str]` | `VARCHAR(200)` | `NOT NULL` | Post title |
| `content` | `Mapped[str]` | `TEXT` | `NOT NULL` | Full post body |
| `user_id` | `Mapped[int]` | `INTEGER` | `NOT NULL`, `FOREIGN KEY -> users.id ON DELETE CASCADE` | Owning user |

### Foreign Key & Inverse Relationship

```python
user_id: Mapped[int] = mapped_column(
    ForeignKey("users.id", ondelete="CASCADE"),
    nullable=False
)

user: Mapped["User"] = relationship(
    back_populates="posts"
)
```

- `ondelete="CASCADE"` enforces cascading deletes at the **PostgreSQL level** — even raw SQL deletes or bulk statements like `db.execute(delete(User))` (used in `tests/conftest.py`) automatically delete related posts.
- Combining ORM `cascade="all, delete-orphan"` with DB `ondelete="CASCADE"` covers both ORM and direct SQL deletions.

---

## Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    users ||--o{ posts : "has many"
    users {
        int id PK "Identity(always=True)"
        varchar_100 name "NOT NULL"
        varchar_255 email "UNIQUE, NOT NULL"
        int age "NOT NULL"
        varchar_10 gender "NOT NULL"
        varchar_20 phone "NULLABLE"
    }
    posts {
        int id PK "Identity(always=True)"
        varchar_200 title "NOT NULL"
        text content "NOT NULL"
        int user_id FK "REFERENCES users(id) ON DELETE CASCADE"
    }
```

---

## Current Project Notes
- `phone` exists in the `users` table and `User` model, but is not yet exposed in `schemas/user.py`.
- `Post` has a model and migration, but does not yet have a schema, repository, service, or router — a great next feature to build using the exact same architecture.
