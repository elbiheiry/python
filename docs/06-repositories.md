# 06 — Repository Layer (`repositories/`)

Source files:
- [repositories/generic_repository.py](../repositories/generic_repository.py)
- [repositories/user_repository.py](../repositories/user_repository.py)

The **Repository layer** is the **only place in the project that executes SQLAlchemy queries and talks directly to the database**.

**Why use the Repository Pattern?**
1. Keeps SQL and SQLAlchemy details out of `services/` and `api/routes/`.
2. Eliminates duplicating `add / commit / refresh / rollback / get / delete` across every model (`User`, `Post`, `Comment`, ...).
3. Centralizes query changes in a single layer.
4. Makes service-layer unit testing easy by allowing a fake repository implementing `IUserRepository`.

---

## Part 1: `GenericRepository[T]` (`repositories/generic_repository.py`)

`GenericRepository` is the reusable base class providing all 5 standard CRUD operations for any SQLAlchemy ORM model.

### 1. Generic Type Variable & Class Definition

```python
from typing import Any, Generic, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

from database import Base

T = TypeVar("T", bound=Base)


class GenericRepository(Generic[T]):
```

- `T = TypeVar("T", bound=Base)`:
  - `T` is a generic type, **restricted to subclasses of SQLAlchemy's `Base`** (e.g. `User`, `Post` — not arbitrary types like `int` or `str`).
  - Unlike `interfaces/repository_interface.py` (which uses an unbound `TypeVar("T")`), this concrete implementation is explicitly SQLAlchemy-based.
- `class GenericRepository(Generic[T])`:
  - When subclassed as `GenericRepository[User]`, type checkers know `get_all()` returns `list[User]` and `get_by_id()` returns `User | None`.

### 2. Constructor (`__init__`)

```python
def __init__(self, model: type[T], db: Session):
    self.model = model
    self.db = db
```

- `model: type[T]`: the model **class** itself (e.g. `User`, not a `User()` instance). Used in `select(self.model)` and `self.model(**data)`.
- `db: Session`: the per-request SQLAlchemy session injected from [core/dependencies.py](../core/dependencies.py).
  - **Important:** repositories **never** call `db.close()`. Ownership stays with `get_db()`, which created the session.

---

### 3. Step-by-Step Walkthrough of Every Method

#### A) `get_all()` — Fetch All Records

```python
def get_all(self) -> list[T]:
    statement = select(self.model)
    return list(self.db.scalars(statement).all())
```

1. `select(self.model)`: builds a SQLAlchemy 2.0 `SELECT` statement:
   ```sql
   SELECT users.id, users.name, users.email, users.age, users.gender, users.phone
   FROM users
   ```
2. `self.db.scalars(statement)`: executes the query and yields **ORM model instances directly** (`User`, `User`, ...) instead of single-element row tuples `(User,)`.
3. `.all()`: materializes all rows from the result iterator.
4. `list(...)`: converts to a concrete Python `list[T]` matching the `IRepository` contract.

> Returns `[]` (empty list) when the table is empty — never `None`.

---

#### B) `get_by_id()` — Fetch One Record by Primary Key

```python
def get_by_id(self, entity_id: int) -> T | None:
    return self.db.get(self.model, entity_id)
```

**Why `self.db.get()` instead of `select(...).where(id == ...)`?**
1. Cleaner and specifically designed for primary key lookups.
2. **Checks the Session's Identity Map (in-memory cache) first** — if the entity was already loaded during the same request, it returns immediately without issuing another SQL query.
3. Returns `None` if no matching row exists.

---

#### C) `create()` — Insert a New Record

```python
def create(self, data: dict[str, Any]) -> T:
    entity = self.model(**data)

    try:
        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)
    except Exception:
        self.db.rollback()
        raise

    return entity
```

1. `entity = self.model(**data)`:
   - Unpacks the dict into keyword arguments (e.g. `User(name="Ali", email="a@b.com", age=25, gender="male")`).
   - At this point the object is *transient* (exists only in Python memory).
2. `self.db.add(entity)`:
   - Stages the object in the session (*pending* state). No `INSERT` has run yet.
3. `self.db.commit()`:
   - Sends `INSERT INTO users ...` to PostgreSQL and commits the transaction.
4. `self.db.refresh(entity)`:
   - Executes a quick `SELECT` to load database-generated values (such as `id` from `Identity(always=True)` or future column defaults) back into `entity`.
5. `except Exception: self.db.rollback(); raise`:
   - **Critical step:** if anything fails (e.g. `IntegrityError` on a duplicate email), `rollback()` restores the session to a clean state instead of leaving it broken (`PendingRollbackError`).
   - Bare `raise` re-throws the **exact original exception** with its original traceback.
6. `return entity`: returns the persisted model instance with its generated `id`.

---

#### D) `update()` — Modify an Existing Record

```python
def update(
    self,
    entity_id: int,
    data: dict[str, Any]
) -> T | None:
    entity = self.get_by_id(entity_id)

    if entity is None:
        return None

    try:
        for key, value in data.items():
            setattr(entity, key, value)

        self.db.commit()
        self.db.refresh(entity)
    except Exception:
        self.db.rollback()
        raise

    return entity
```

1. `entity = self.get_by_id(entity_id)`: loads the target row.
2. `if entity is None: return None`: signals to the service that the record does not exist.
3. `for key, value in data.items(): setattr(entity, key, value)`:
   - Dynamically sets attributes (equivalent to `entity.name = "Ahmed"`).
   - SQLAlchemy tracks dirty fields automatically and only updates changed columns.
4. `self.db.commit()`: executes `UPDATE users SET ... WHERE id = ...` and persists changes.
5. `self.db.refresh(entity)`: reloads the latest DB state into `entity`.
6. `except Exception: self.db.rollback(); raise`: rolls back the failed transaction and re-raises.
7. `return entity`: returns the updated instance.

---

#### E) `delete()` — Remove a Record

```python
def delete(self, entity_id: int) -> T | None:
    entity = self.get_by_id(entity_id)

    if entity is None:
        return None

    try:
        self.db.delete(entity)
        self.db.commit()
    except Exception:
        self.db.rollback()
        raise

    return entity
```

1. `entity = self.get_by_id(entity_id)`: verifies existence and retains the object to return.
2. `if entity is None: return None`: returns `None` if missing.
3. `self.db.delete(entity)`: marks the row for deletion (related `posts` are also removed via `cascade="all, delete-orphan"` and DB `ondelete="CASCADE"`).
4. `self.db.commit()`: executes `DELETE FROM users WHERE id = ...` and commits.
   - **Note:** `db.refresh(entity)` is **not** called here because the row no longer exists in PostgreSQL.
5. `except Exception: self.db.rollback(); raise`: rolls back on error and re-raises.
6. `return entity`: returns the deleted instance (attributes remain readable thanks to `expire_on_commit=False` in `database.py`).

---

## Part 2: `UserRepository` (`repositories/user_repository.py`)

`UserRepository` inherits all 5 CRUD methods from `GenericRepository[User]` and adds user-specific queries.

```python
from sqlalchemy import select
from sqlalchemy.orm import Session

from models.user import User
from repositories.generic_repository import GenericRepository


class UserRepository(GenericRepository[User]):

    def __init__(self, db: Session):
        super().__init__(User, db)

    def search_users(self, name: str) -> list[User]:
        statement = select(User).where(
            User.name.ilike(f"%{name}%")
        )

        return list(self.db.scalars(statement).all())
```

### Breakdown
1. `class UserRepository(GenericRepository[User])`:
   - Inherits `get_all()`, `get_by_id()`, `create()`, `update()`, and `delete()` typed for `User`.
   - Structurally satisfies `IUserRepository`.
2. `super().__init__(User, db)`:
   - Fixes `self.model` to `User` so callers only pass `UserRepository(db)`.
3. `search_users(self, name: str) -> list[User]`:
   - `User.name.ilike(f"%{name}%")`:
     - `ilike` = PostgreSQL **case-insensitive `LIKE`**.
     - `%` wildcards match substrings anywhere inside `name` (e.g. `"MOH"` matches `"Mohamed"`).
     - Passed as a **bound SQL parameter**, protecting against SQL injection.
   - Returns `list[User]` (or `[]` when there are no matches).

---

## Summary of Methods on `UserRepository`

| Method | Defined In | Approximate SQL | When Missing |
|---|---|---|---|
| `get_all()` | `GenericRepository` | `SELECT * FROM users` | `[]` |
| `get_by_id(id)` | `GenericRepository` | `SELECT * FROM users WHERE id = :id` | `None` |
| `create(data)` | `GenericRepository` | `INSERT INTO users ... RETURNING *` | Rolls back & raises |
| `update(id, data)` | `GenericRepository` | `UPDATE users SET ... WHERE id = :id` | `None` |
| `delete(id)` | `GenericRepository` | `DELETE FROM users WHERE id = :id` | `None` |
| `search_users(name)` | `UserRepository` | `SELECT * FROM users WHERE name ILIKE :pat` | `[]` |

---

## Adding a New Repository (Example: `PostRepository`)

Since [models/post.py](../models/post.py) already exists, adding its repository takes only a few lines:

```python
# repositories/post_repository.py
from sqlalchemy import select
from sqlalchemy.orm import Session

from models.post import Post
from repositories.generic_repository import GenericRepository


class PostRepository(GenericRepository[Post]):

    def __init__(self, db: Session):
        super().__init__(Post, db)

    def get_by_user_id(self, user_id: int) -> list[Post]:
        statement = select(Post).where(Post.user_id == user_id)
        return list(self.db.scalars(statement).all())
```

You get full CRUD with transaction safety (`commit` / `refresh` / `rollback`) out of the box without duplicating a single line.
