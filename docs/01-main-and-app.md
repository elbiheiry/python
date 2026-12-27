# 01 — Entrypoint & Error Handling (`main.py`)

Source file: [main.py](../main.py)

`main.py` creates the **FastAPI** application instance, configures global exception handlers so every error shares the same JSON format, exposes basic root/health endpoints, and mounts feature routers.

---

## 1. Creating the FastAPI App

```python
app = FastAPI(
    title="FDE Journey API",
    version="1.0.0"
)
```

- `title` and `version` appear automatically in Swagger UI (`/docs`) and `/openapi.json`.
- `app` is the ASGI application served by `uvicorn main:app --reload`.

---

## 2. Global Exception Handlers

Instead of letting FastAPI return inconsistent error shapes, two global handlers enforce a single error contract across the entire API:

```json
{
  "success": false,
  "message": "...",
  "errors": ...
}
```

This makes error handling predictable for any frontend, mobile app, or API consumer.

### A) `validation_exception_handler` (HTTP `422`)

```python
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    errors = []

    for error in exc.errors():
        errors.append({
            "field": ".".join(str(x) for x in error["loc"][1:]),
            "message": error["msg"],
            "type": error["type"]
        })

    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "message": "Validation failed",
            "errors": errors
        }
    )
```

**Step-by-step breakdown:**
- `@app.exception_handler(RequestValidationError)`: intercepts any request validation failure (body, query, or path parameters) raised by Pydantic/FastAPI.
- `exc.errors()`: returns a list of dicts describing every failing field.
- `error["loc"][1:]`:
  - FastAPI puts the parameter location first in `loc` (e.g. `("body", "email")`, `("query", "name")`, `("path", "user_id")`).
  - Slicing `[1:]` drops the location prefix so only the field path remains.
  - `".".join(...)` formats nested fields cleanly (e.g. `"address.city"`).
- `status_code=422`: HTTP Unprocessable Entity (standard for validation failures).
- `errors`: list of `{field, message, type}` objects.

**Example response for invalid input:**
```json
{
  "success": false,
  "message": "Validation failed",
  "errors": [
    {
      "field": "name",
      "message": "String should have at least 3 characters",
      "type": "string_too_short"
    },
    {
      "field": "email",
      "message": "value is not a valid email address: ...",
      "type": "value_error"
    }
  ]
}
```

### B) `http_exception_handler` (e.g. HTTP `404`)

```python
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "message": exc.detail,
            "errors": None
        },
        headers=exc.headers
    )
```

**Why this matters:**
- When `UserService` raises `HTTPException(status_code=404, detail="User not found")`, FastAPI's default output is `{"detail": "User not found"}`.
- This handler converts it into the unified shape:
  ```json
  {
    "success": false,
    "message": "User not found",
    "errors": null
  }
  ```
- `headers=exc.headers`: preserves any custom HTTP headers attached to the exception (important later for responses like `401 Unauthorized` with `WWW-Authenticate`).

---

## 3. Root & Health Endpoints

```python
@app.get("/")
async def root():
    return {"message": "FDE API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

- `GET /`: quick smoke-check message confirming the API is reachable.
- `GET /health`: standard liveness endpoint used by Docker, Kubernetes, or load balancers. Covered by `test_health_check` in `tests/test_user.py`.

> **Why `async def` here while `api/routes/users.py` uses `def`?**
> `root` and `health_check` perform no blocking I/O. The user routes use synchronous SQLAlchemy `Session` calls, so defining them as `def` lets FastAPI run them in a worker threadpool without blocking the event loop.

---

## 4. Registering Routers

```python
app.include_router(user_routes.router, prefix="/users", tags=["users"])
```

- Mounts all routes defined in `api/routes/users.py` under `/users`.
- `tags=["users"]`: groups those endpoints together under the `users` section in Swagger UI.

> When adding a new feature (for example `posts`), create `api/routes/posts.py` and register it here with one line:
> ```python
> app.include_router(post_routes.router, prefix="/posts", tags=["posts"])
> ```

---

## Future Improvement Note
- Unhandled database errors (such as `IntegrityError` when inserting a duplicate `email` against the `UNIQUE` constraint) currently fall through as `500 Internal Server Error`. Adding a dedicated handler for `IntegrityError` (or checking uniqueness in the service) can return a clean `409 Conflict` response.
