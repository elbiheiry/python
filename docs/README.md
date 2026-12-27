# FDE Journey API — Documentation Index

These docs explain everything built in the project so far in detail. Each architectural layer has its own dedicated file so you can quickly jump to any part and understand **what it is, why it exists, and what every line does**.

> **Note:** If you come from **PHP / Laravel**, you will find quick comparisons where they help clarify concepts.

---

## Documentation Map

| # | File | Topic | Covered Source Files |
|---:|---|---|---|
| 00 | [README.md](./README.md) | Index, architecture, request lifecycle, `requirements.txt`, `.gitignore`, `Learn.py` | `requirements.txt`, `.gitignore`, `Learn.py` |
| 01 | [01-main-and-app.md](./01-main-and-app.md) | App entrypoint, unified error handlers, router registration | `main.py` |
| 02 | [02-database-and-env.md](./02-database-and-env.md) | Database connection, `engine`, `SessionLocal`, and `Base` | `database.py`, `.env` |
| 03 | [03-models.md](./03-models.md) | Database tables and relationships (ORM Models) | `models/__init__.py`, `models/user.py`, `models/post.py` |
| 04 | [04-schemas.md](./04-schemas.md) | Input validation and response DTOs (Pydantic v2) | `schemas/user.py` |
| 05 | [05-interfaces.md](./05-interfaces.md) | Contracts (`Protocol`) and Dependency Inversion | `interfaces/repository_interface.py`, `interfaces/user_repository_interface.py`, `interfaces/user_service_interface.py` |
| 06 | [06-repositories.md](./06-repositories.md) | Complete data access layer: `GenericRepository` and `UserRepository` | `repositories/generic_repository.py`, `repositories/user_repository.py` |
| 07 | [07-services.md](./07-services.md) | Business logic layer (`UserService`) | `services/user_service.py` |
| 08 | [08-dependencies.md](./08-dependencies.md) | Dependency injection and DB session lifecycle | `core/dependencies.py` |
| 09 | [09-routes.md](./09-routes.md) | HTTP endpoints, `APIRouter`, and route ordering | `api/routes/users.py` |
| 10 | [10-migrations.md](./10-migrations.md) | Alembic setup and database schema migrations | `alembic.ini`, `migrations/env.py`, `migrations/versions/*.py` |
| 11 | [11-testing.md](./11-testing.md) | Automated integration tests with `pytest` and `TestClient` | `tests/conftest.py`, `tests/test_user.py` |

---

## Project Structure

```text
day01/
├── .env                          # Environment variables (secrets & DB URLs - ignored by Git)
├── .gitignore                    # Files excluded from Git
├── alembic.ini                   # Base Alembic configuration
├── database.py                   # Engine + SessionLocal + Base
├── main.py                       # FastAPI entrypoint + global exception handlers
├── requirements.txt              # Application and testing dependencies
├── api/
│   └── routes/
│       └── users.py              # Endpoints under /users
├── core/
│   └── dependencies.py           # Dependency injection providers
├── interfaces/
│   ├── repository_interface.py       # Generic repository contract
│   ├── user_repository_interface.py  # User repository contract
│   └── user_service_interface.py     # User service contract
├── migrations/
│   ├── env.py                    # Alembic runtime environment linked to Base.metadata
│   ├── README
│   ├── script.py.mako            # Template used to generate migration scripts
│   └── versions/
│       ├── bd2a5137e3dd_create_users_table.py
│       ├── 27f9dbfc83a2_add_phone_to_users.py
│       └── 3788177edf23_create_posts_table.py
├── models/
│   ├── __init__.py               # Exports models so all are registered on Base.metadata
│   ├── user.py                   # users table
│   └── post.py                   # posts table
├── repositories/
│   ├── generic_repository.py     # Reusable CRUD operations for any SQLAlchemy model
│   └── user_repository.py        # User CRUD + search_users
├── schemas/
│   └── user.py                   # Pydantic schemas (UserCreate, UserUpdate, UserResponse)
├── services/
│   └── user_service.py           # User business logic
└── tests/
    ├── conftest.py               # Test DB setup + Alembic upgrade + client fixture
    └── test_user.py              # 9 API integration tests
```

---

## Architecture & Request Lifecycle

The project follows a **Layered Architecture** where higher layers depend on **interfaces (`Protocol`)** instead of concrete implementations:

```mermaid
flowchart LR
    Client["Client / Swagger / curl"] --> Main["main.py (FastAPI + Exception Handlers)"]
    Main --> Route["api/routes/users.py (APIRouter)"]
    Route --> DI["core/dependencies.py (Depends)"]
    DI --> Service["services/user_service.py (UserService)"]
    Service --> Repo["repositories/user_repository.py (UserRepository)"]
    Repo --> Generic["repositories/generic_repository.py (GenericRepository)"]
    Generic --> DB["PostgreSQL (SQLAlchemy Session)"]
```

### Walkthrough: `POST /users`
1. **FastAPI (`main.py`)** receives the HTTP request and dispatches it to the router mounted at `/users`.
2. **Validation (`schemas/user.py`)**: FastAPI parses the JSON body into `UserCreate` and runs all validators (`str_strip_whitespace`, `StrictStr`, `min_length`, `EmailStr`, `age`, `Literal`, `validate_name`).
   - If validation fails, `RequestValidationError` is raised and caught by `validation_exception_handler` in `main.py`, returning a standardized `422` JSON response.
3. **Dependency Injection (`core/dependencies.py`)**:
   - Runs `get_db()` to open a `Session` from `SessionLocal()`.
   - Runs `get_user_repository(db)` to build `UserRepository(db)`.
   - Runs `get_user_service(repository)` to build `UserService(repository)`.
4. **Route (`api/routes/users.py`)** calls `service.create_user(user)`.
5. **Service (`services/user_service.py`)** converts the schema to a `dict` using `user.model_dump()` and calls `self.repository.create(...)`.
6. **Repository (`repositories/generic_repository.py`)** runs `User(**data)` -> `db.add(entity)` -> `db.commit()` -> `db.refresh(entity)` (rolling back on any exception).
7. **Response Serialization (`schemas/user.py`)**: FastAPI serializes the returned SQLAlchemy `User` object through `UserResponse` (`from_attributes=True`) and responds with HTTP `201`.
8. **Cleanup (`core/dependencies.py`)**: Once the response is sent, the `finally: db.close()` block executes to release the DB connection back to the pool.

---

## Dependencies (`requirements.txt`)

### Application Dependencies
| Package | Version Constraint | Purpose |
|---|---|---|
| `fastapi` | `>=0.115,<1.0` | Web framework for routing, validation, DI, and OpenAPI/Swagger UI |
| `uvicorn[standard]` | `>=0.30,<1.0` | ASGI server to run FastAPI (e.g. `uvicorn main:app --reload`) |
| `sqlalchemy` | `>=2.0,<3.0` | ORM for database access using Python classes |
| `psycopg[binary]` | `>=3.2,<4.0` | PostgreSQL driver (`psycopg` v3) |
| `python-dotenv` | `>=1.0,<2.0` | Loads environment variables from `.env` |
| `pydantic[email]` | `>=2.0,<3.0` | Data validation plus `EmailStr` support (`email-validator`) |
| `alembic` | `>=1.13,<2.0` | Database migration tool for SQLAlchemy |

### Testing Dependencies
| Package | Version Constraint | Purpose |
|---|---|---|
| `pytest` | `>=8.0,<10.0` | Test runner and fixture framework |
| `httpx` | `>=0.27,<1.0` | Required internally by `fastapi.testclient.TestClient` |

---

## `.gitignore`

Keeps sensitive and generated files out of Git:
- `.venv/`, `venv/`: virtual environments.
- `__pycache__/`, `*.py[cod]`: compiled Python bytecode.
- `.pytest_cache/`, `.mypy_cache/`, `.ruff_cache/`: tool caches.
- `.env`, `.env.*`: secrets and local database URLs.
- `!.env.example`: explicitly allows committing a safe example env file.

---

## `Learn.py`

A standalone practice script (not imported by the API) covering Python fundamentals:
1. Variables & data types
2. Lists & dictionaries
3. List comprehensions vs `for` loops
4. Functions & type hints (with a PHP comparison)
5. Mutable vs immutable objects (`list` vs `int`)
6. `async` / `await` and concurrent execution with `asyncio.gather`

---

## Quick Commands

```powershell
# Start the development server with auto-reload
uvicorn main:app --reload

# Apply all pending migrations to the database
alembic upgrade head

# Run the test suite
pytest
```

Once the server is running:
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
