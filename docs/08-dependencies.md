# 08 — Dependency Injection (`core/dependencies.py`)

Source file: [core/dependencies.py](../core/dependencies.py)

This module wires all architectural layers together using FastAPI's built-in **Dependency Injection (`Depends`)** system (similar to Laravel's **Service Container**).

---

## 1. Dependency Graph

For every request hitting an endpoint under `/users`, FastAPI resolves this chain in order:

```mermaid
flowchart LR
    S["get_db()<br/>SessionLocal()"] --> R["get_user_repository(db)<br/>UserRepository(db)"]
    R --> Svc["get_user_service(repository)<br/>UserService(repository)"]
    Svc --> E["Route Endpoint<br/>service: IUserService"]
```

After the response is sent, FastAPI resumes `get_db()` and runs `finally: db.close()`.

---

## 2. Provider Functions

### A) `get_db()` — Database Session Lifecycle

```python
def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
```

- Uses `yield` (generator dependency) rather than `return`.
- **Before `yield`**: opens a fresh `Session` dedicated to this single request.
- **`yield db`**: hands the session to downstream dependencies (`get_user_repository`) and pauses execution.
- **`finally: db.close()`**: **always** executes after the endpoint finishes — whether it succeeds or raises an exception — returning the connection to the pool.
- Without `try ... finally`, connections would leak under errors and eventually exhaust PostgreSQL's connection limit.

---

### B) `get_user_repository()`

```python
def get_user_repository(
    db: Session = Depends(get_db)
) -> IUserRepository:
    return UserRepository(db)
```

- Resolves `db` via `Depends(get_db)`.
- Instantiates `UserRepository(db)` and returns it typed as **`IUserRepository`**.

---

### C) `get_user_service()`

```python
def get_user_service(
    repository: IUserRepository = Depends(get_user_repository)
) -> IUserService:
    return UserService(repository)
```

- Resolves `repository` via `Depends(get_user_repository)`.
- Instantiates `UserService(repository)` and returns it typed as **`IUserService`**.

---

## 3. Why This Matters for Testing

Because every layer gets its dependencies through `Depends(get_db)`, [tests/conftest.py](../tests/conftest.py) redirects the **entire application** to the test database with a single line — without modifying any route, service, or repository:

```python
app.dependency_overrides[get_db] = override_get_db
```

FastAPI swaps `get_db`, and the rest of the chain (`get_user_repository` -> `get_user_service` -> route) automatically receives the test session.

> You can apply the same trick to override `get_user_repository` or `get_user_service` for fast, DB-free unit tests.
