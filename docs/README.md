# FDE Journey API — Documentation Index

These docs explain the project architecture, the purpose of each layer, and how a request moves through the application.

> **Note:** If you come from **PHP / Laravel**, use the comparisons where they help clarify Python and FastAPI concepts.

---

## Documentation Map

| # | File | Topic | Covered Source Files |
|---:|---|---|---|
| 00 | [README.md](./README.md) | Project index, architecture, request lifecycle, dependencies | Project configuration and source overview |
| 01 | [01-main-and-app.md](./01-main-and-app.md) | App entrypoint, exception handlers, router registration | `main.py` |
| 02 | [02-database-and-env.md](./02-database-and-env.md) | Database connection, engine, sessions, and Base | `database.py`, `.env` |
| 03 | [03-models.md](./03-models.md) | Database tables and relationships | `models/__init__.py`, `models/user.py`, `models/post.py` |
| 04 | [04-schemas.md](./04-schemas.md) | Input validation and response DTOs | `schemas/user.py`, `schemas/post.py` |
| 05 | [05-interfaces.md](./05-interfaces.md) | Protocol contracts and Dependency Inversion | `interfaces/*` |
| 06 | [06-repositories.md](./06-repositories.md) | Generic and entity-specific data access | `repositories/*` |
| 07 | [07-services.md](./07-services.md) | User and Post business logic | `services/*` |
| 08 | [08-dependencies.md](./08-dependencies.md) | Dependency injection and DB session lifecycle | `core/dependencies.py` |
| 09 | [09-routes.md](./09-routes.md) | HTTP endpoints and route ordering | `api/routes/users.py`, `api/routes/posts.py` |
| 10 | [10-migrations.md](./10-migrations.md) | Alembic setup and schema migrations | `alembic.ini`, `migrations/*` |
| 11 | [11-testing.md](./11-testing.md) | Automated tests | `tests/*` |

---

## Project Structure

```text
day01/
├── .env
├── .gitignore
├── alembic.ini
├── database.py
├── main.py
├── requirements.txt
├── api/
│   └── routes/
│       ├── users.py
│       └── posts.py
├── core/
│   └── dependencies.py
├── interfaces/
│   ├── repository_interface.py
│   ├── user_repository_interface.py
│   ├── user_service_interface.py
│   ├── post_repository_interface.py
│   └── post_service_interface.py
├── migrations/
│   ├── env.py
│   └── versions/
│       ├── bd2a5137e3dd_create_users_table.py
│       ├── 27f9dbfc83a2_add_phone_to_users.py
│       └── 3788177edf23_create_posts_table.py
├── models/
│   ├── __init__.py
│   ├── user.py
│   └── post.py
├── repositories/
│   ├── generic_repository.py
│   ├── user_repository.py
│   └── post_repository.py
├── schemas/
│   ├── user.py
│   └── post.py
├── services/
│   ├── user_service.py
│   └── post_service.py
└── tests/
    ├── conftest.py
    └── test_user.py
```

---

## Architecture & Request Lifecycle

The application follows a layered architecture. Routes depend on service interfaces, services depend on repository interfaces, and repositories handle SQLAlchemy queries and persistence.

```mermaid
flowchart TD
    Client[Client / Swagger] --> Main[FastAPI app]
    Main --> Routes[User and Post routes]
    Routes --> DI[Dependency providers]
    DI --> Services[UserService / PostService]
    Services --> Repos[UserRepository / PostRepository]
    Repos --> Generic[GenericRepository]
    Generic --> DB[(PostgreSQL)]
```

### Example: creating a post

1. FastAPI matches the request to `POST /posts`.
2. FastAPI validates the JSON body using `PostCreate`.
3. Dependency injection provides `PostService`, `PostRepository`, and `UserRepository`, all using the request's database session.
4. `PostService.create_post()` checks that the referenced user exists.
5. The service passes the validated data to `PostRepository`, which inherits the common create operation from `GenericRepository`.
6. The repository creates and commits the SQLAlchemy `Post` model.
7. FastAPI serializes the returned model using `PostResponse` and its nested `PostAuthor` schema.
8. The database session is closed by the dependency cleanup code.

### Example: updating a post

The `PATCH /posts/{post_id}` endpoint accepts only the fields being changed. The service rejects an empty update and rejects an explicitly null `user_id`; when a new `user_id` is supplied, it verifies that the user exists before updating the post.

---

## Dependencies

| Package | Purpose |
|---|---|
| `fastapi` | HTTP framework, routing, validation, dependency injection |
| `uvicorn` | ASGI development and production server |
| `sqlalchemy` | ORM and database access |
| `psycopg` | PostgreSQL driver |
| `pydantic[email]` | Request validation and email validation |
| `alembic` | Database schema migrations |
| `python-dotenv` | Loading local environment variables |
| `pytest`, `httpx` | Automated testing |

---

## Useful Commands

```powershell
# Start the development server
uvicorn main:app --reload

# Apply database migrations
alembic upgrade head

# Run the test suite (documented here; testing was not part of this review)
pytest
```

Swagger UI: `http://127.0.0.1:8000/docs`

ReDoc: `http://127.0.0.1:8000/redoc`
