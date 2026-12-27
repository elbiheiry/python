# 09 — Routes & Endpoints (`api/routes/users.py`)

Source file: [api/routes/users.py](../api/routes/users.py)

The **Routes layer** handles **HTTP concerns only**:
- URL paths and HTTP methods (`GET`, `POST`, `PUT`, `DELETE`).
- Request bodies, query parameters, and path parameters.
- `response_model` and `status_code`.
- Injecting `service: IUserService = Depends(get_user_service)` and returning its result.

There is **no** SQL or business logic here (**Thin Router / Thin Controller** pattern).

---

## 1. Router Setup

```python
router = APIRouter()
```

Registered in [main.py](../main.py):
```python
app.include_router(user_routes.router, prefix="/users", tags=["users"])
```

Every path defined in `users.py` is prefixed with `/users`.

---

## 2. Endpoints Reference

| # | Method | Full Path | Handler | Status Code | Input | Response Model | Description |
|---:|---|---|---|---:|---|---|---|
| 1 | `POST` | `/users` | `create_user` | `201 Created` | Body: `UserCreate` | `UserResponse` | Create a new user |
| 2 | `GET` | `/users` | `get_users` | `200 OK` | — | `list[UserResponse]` | List all users |
| 3 | `GET` | `/users/search?name=...` | `search_users` | `200 OK` | Query: `name: str` | `list[UserResponse]` | Case-insensitive partial name search |
| 4 | `GET` | `/users/{user_id}` | `get_user` | `200 OK` | Path: `user_id: int` | `UserResponse` | Fetch one user or return `404` |
| 5 | `PUT` | `/users/{user_id}` | `update_user` | `200 OK` | Path: `user_id: int`, Body: `UserUpdate` | `UserResponse` | Update a user or return `404` |
| 6 | `DELETE` | `/users/{user_id}` | `delete_user` | `204 No Content` | Path: `user_id: int` | None (`b""`) | Delete a user or return `404` |

*(In addition to `GET /` and `GET /health` defined in [main.py](../main.py).)*

---

## 3. Important Design Details

### A) Route Ordering: `/search` Must Come Before `/{user_id}`
```python
@router.get("/search", response_model=list[UserResponse])
def search_users(...): ...

@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int, ...): ...
```
- FastAPI matches routes **in the order they are registered**.
- If `/{user_id}` is declared before `/search`, a request to `GET /users/search?name=ali` matches `/{user_id}` with `user_id="search"` and fails `int` parsing (`422 int_parsing`).
- Rule of thumb: **always register static paths before dynamic path parameters.**

### B) Using `""` Instead of `"/"`
- With `prefix="/users"`, using `""` registers `/users` directly, avoiding `307 Temporary Redirect` responses on `POST /users` or `GET /users`.

### C) Why Handlers Use `def` Instead of `async def`
- The repository uses a **synchronous** SQLAlchemy `Session` (`psycopg` sync mode).
- In FastAPI:
  - Calling blocking sync DB code inside `async def` **blocks the event loop** and stalls all concurrent requests.
  - Using plain `def` tells FastAPI to run the handler safely inside a **threadpool**.

### D) `DELETE` Returning `204` with `None`
- HTTP `204 No Content` means success with an empty body.
- Verified in `tests/test_user.py`: `delete_response.status_code == 204` and `delete_response.content == b""`.

---

## 4. What `response_model` Does
Even if the service returns a SQLAlchemy `User` model containing extra columns (such as `phone` or a future `password_hash`), `response_model=UserResponse`:
1. Serializes the object to JSON via `from_attributes=True`.
2. **Filters output** to only the fields declared in `UserResponse` (preventing accidental data leaks).
3. Documents the exact response schema in Swagger UI (`/docs`).
