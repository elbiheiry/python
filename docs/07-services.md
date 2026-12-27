# 07 — Service Layer (`services/user_service.py`)

Source file: [services/user_service.py](../services/user_service.py)

The **Service layer** holds **business logic and application rules**. It sits directly between **routes** (HTTP concerns) and **repositories** (database concerns).

---

## 1. Class Definition & Constructor Injection

```python
class UserService(IUserService):

    def __init__(self, repository: IUserRepository):
        self.repository = repository
```

- Explicitly conforms to [IUserService](../interfaces/user_service_interface.py).
- Accepts **`IUserRepository`** (the contract), not the concrete `UserRepository`.
- Never creates a `Session` or `UserRepository` itself — [core/dependencies.py](../core/dependencies.py) injects it.

---

## 2. Method Overview

| Method | Input | Behavior | Return |
|---|---|---|---|
| `get_users()` | — | Calls `self.repository.get_all()` | `list[User]` |
| `create_user(user)` | `UserCreate` | Converts schema via `user.model_dump()` and calls `self.repository.create(...)` | `User` |
| `search_users(name)` | `str` | Calls `self.repository.search_users(name)` | `list[User]` |
| `get_user(user_id)` | `int` | Calls `get_by_id(user_id)`; raises `HTTPException(404)` if `None` | `User` |
| `update_user(user_id, user)` | `int`, `UserUpdate` | Calls `update(user_id, user.model_dump(exclude_unset=True))`; raises `HTTPException(404)` if `None` | `User` |
| `delete_user(user_id)` | `int` | Calls `delete(user_id)`; raises `HTTPException(404)` if `None` | `User` |

---

## 3. Key Implementation Details

### A) `model_dump()` vs `model_dump(exclude_unset=True)`
- `create_user`:
  ```python
  return self.repository.create(user.model_dump())
  ```
  `model_dump()` (Pydantic v2's replacement for `.dict()`) converts `UserCreate` into a plain `dict` for `GenericRepository.create()`.
- `update_user`:
  ```python
  updated_user = self.repository.update(
      user_id,
      user.model_dump(exclude_unset=True)
  )
  ```
  `exclude_unset=True` includes only fields explicitly provided in the incoming request payload (ignoring defaults).
  > **Note:** Since all fields on `UserUpdate` are currently required, every field is always set. This option is ready for when you introduce optional fields (e.g. a `PATCH` endpoint).

### B) Handling Missing Records (`404`)
In `get_user`, `update_user`, and `delete_user`:
```python
if user is None:
    raise HTTPException(
        status_code=404,
        detail="User not found"
    )
```
- The repository returns `None` (pure data result).
- The service interprets `None` as a missing resource and raises `HTTPException(404)`.
- `http_exception_handler` in [main.py](../main.py) formats it as:
  ```json
  {
    "success": false,
    "message": "User not found",
    "errors": null
  }
  ```

### C) Single Lookup on Update & Delete
- `update_user` and `delete_user` call `self.repository.update(...)` / `self.repository.delete(...)` directly without an extra `get_user()` call beforehand.
- Because the repository already fetches the row and returns `None` when absent, each operation executes only **one** `SELECT` query instead of two.

---

## Architecture Notes for Later
- `UserService` currently imports `HTTPException` from `fastapi`. In stricter Clean Architecture setups, services raise domain exceptions (e.g. `UserNotFoundError`) and a route or global handler maps them to HTTP `404` so the service can also run outside FastAPI (CLI scripts, background workers). For the current scope, `HTTPException` is clean and practical.
- Future business rules (duplicate email checks returning `409`, password hashing, welcome emails, authorization checks) belong in `UserService`.
