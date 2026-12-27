# 05 — Interfaces & Contracts (`interfaces/`)

Source files:
- [interfaces/repository_interface.py](../interfaces/repository_interface.py)
- [interfaces/user_repository_interface.py](../interfaces/user_repository_interface.py)
- [interfaces/user_service_interface.py](../interfaces/user_service_interface.py)

The interfaces use `typing.Protocol` to enforce the **Dependency Inversion Principle (DIP)**:
> High-level layers (`routes`, `services`) depend on **abstractions (contracts)**, not on concrete implementation details (`SQLAlchemy`).

---

## 1. How `Protocol` Works in Python

Comparison with **PHP**:
- In PHP, a class must explicitly declare `class UserRepository implements IUserRepository`.
- In Python, `Protocol` uses **structural subtyping** (*static duck typing*):
  - A class does **not** have to inherit from the `Protocol`.
  - As long as it defines the same method names, parameter types, and return types, type checkers (`mypy`, `pyright`, IDE) treat it as satisfying the interface automatically.
- That is why:
  - `GenericRepository` does not inherit from `IRepository`, yet satisfies its contract.
  - `UserRepository` inherits only from `GenericRepository[User]`, yet `get_user_repository()` returns it typed as `IUserRepository`.
  - `UserService` explicitly inherits `class UserService(IUserService):`, which is also valid and makes intent explicit.
- **What does `...` (Ellipsis) mean?**
  Inside a `Protocol`, `...` indicates a method signature without a body — the contract only declares what must exist, while concrete classes provide the implementation.

---

## 2. `IRepository[T]` (`interfaces/repository_interface.py`)

```python
from typing import Any, Generic, Protocol, TypeVar

T = TypeVar("T")


class IRepository(Protocol, Generic[T]):

    def get_all(self) -> list[T]:
        ...

    def get_by_id(self, entity_id: int) -> T | None:
        ...

    def create(self, data: dict[str, Any]) -> T:
        ...

    def update(self, entity_id: int, data: dict[str, Any]) -> T | None:
        ...

    def delete(self, entity_id: int) -> T | None:
        ...
```

### Details
- `T = TypeVar("T")`: generic entity type variable (`User`, `Post`, etc.).
  - Deliberately **not** bound to SQLAlchemy's `Base` so the interface stays decoupled from SQLAlchemy.
- `class IRepository(Protocol, Generic[T])`: combines a structural contract with generics (e.g. `IRepository[User]`).
- Declares the 5 standard CRUD operations:
  - `get_all() -> list[T]`
  - `get_by_id(entity_id: int) -> T | None`
  - `create(data: dict[str, Any]) -> T`
  - `update(entity_id: int, data: dict[str, Any]) -> T | None`
  - `delete(entity_id: int) -> T | None`

---

## 3. `IUserRepository` (`interfaces/user_repository_interface.py`)

```python
from typing import Protocol

from interfaces.repository_interface import IRepository
from models.user import User


class IUserRepository(IRepository[User], Protocol):

    def search_users(self, name: str) -> list[User]:
        ...
```

- Specializes `IRepository[User]`, inheriting all 5 CRUD signatures typed specifically for `User`.
- Adds the user-specific query `search_users(self, name: str) -> list[User]`.
- Re-listing `Protocol` in `(IRepository[User], Protocol)` is **required** in Python — without it, the subclass becomes a normal class instead of a `Protocol`.

> **Why this pays off:** `UserService` accepts `repository: IUserRepository`, not `UserRepository`. You can swap in a MongoDB repository or an in-memory fake for unit tests without modifying a single line inside `UserService`.

---

## 4. `IUserService` (`interfaces/user_service_interface.py`)

```python
from typing import Protocol

from models.user import User
from schemas.user import UserCreate, UserUpdate


class IUserService(Protocol):

    def get_users(self) -> list[User]:
        ...

    def create_user(self, user: UserCreate) -> User:
        ...

    def search_users(self, name: str) -> list[User]:
        ...

    def get_user(self, user_id: int) -> User:
        ...

    def update_user(self, user_id: int, user: UserUpdate) -> User:
        ...

    def delete_user(self, user_id: int) -> User:
        ...
```

- This is the contract that the routes layer (`api/routes/users.py`) depends on:
  ```python
  service: IUserService = Depends(get_user_service)
  ```
- Notice the key contract difference between `IUserRepository` and `IUserService`:
  - `IUserRepository`: `get_by_id`, `update`, `delete` return **`User | None`** (the repository does not decide HTTP status codes).
  - `IUserService`: `get_user`, `update_user`, `delete_user` return **`User`** (never `None`), because the service raises `HTTPException(status_code=404)` when a record is missing.

---

## Dependency Graph

```mermaid
flowchart TD
    Route["api/routes/users.py"] -->|depends on| ISvc["IUserService (Protocol)"]
    Svc["UserService"] -.->|implements| ISvc
    Svc -->|depends on| IUserRepo["IUserRepository (Protocol)"]
    IUserRepo -->|extends| IRepo["IRepository[T] (Protocol)"]
    UserRepo["UserRepository"] -.->|satisfies| IUserRepo
    UserRepo -->|inherits| GenRepo["GenericRepository[User]"]
```

---

## Adding a New Interface (Example: `IPostRepository`)
```python
class IPostRepository(IRepository[Post], Protocol):
    def get_by_user_id(self, user_id: int) -> list[Post]:
        ...
```
