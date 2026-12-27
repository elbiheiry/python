# 02 — Database Connection & Environment (`database.py`)

Source file: [database.py](../database.py)

`database.py` loads environment configuration from `.env` and sets up the core **SQLAlchemy 2.0** objects shared across the application: `engine`, `SessionLocal`, and `Base`.

---

## 1. Loading Environment Variables

```python
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
ECHO = os.getenv("ECHO", "False").lower() in ("true", "1", "t")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is not configured")
```

**Line-by-line breakdown:**
- `load_dotenv()`: reads the `.env` file and populates `os.environ` so `os.getenv(...)` can read those values.
- `DATABASE_URL`: database connection string (kept out of source code for security and easy switching between dev, test, and prod).
  - Typical format for `psycopg` v3: `postgresql+psycopg://USER:PASSWORD@HOST:PORT/DB_NAME`
- `ECHO`: optional debug flag (defaults to `"False"`). When set to `true`, `1`, or `t` (case-insensitive), SQLAlchemy logs every generated SQL statement to the terminal.
- `if not DATABASE_URL: raise ValueError(...)`: **Fail Fast** principle — crashes immediately at startup with a clear error message if the connection string is missing.

> **Security reminder:** `.env` is excluded by `.gitignore` and must never be committed to Git. Based on the codebase, the environment variables used are:
> - `DATABASE_URL` (required by the app and Alembic)
> - `ECHO` (optional, default `False`)
> - `TEST_DATABASE_URL` (required by `pytest`, pointing to a separate test DB such as `fde_journey_test`)
> - `ALEMBIC_DATABASE_URL` (optional; temporarily set by `tests/conftest.py` to run migrations against the test DB)

---

## 2. The SQLAlchemy `engine`

```python
engine = create_engine(
    DATABASE_URL,
    echo=ECHO
)
```

- `engine` is the central entry point to PostgreSQL.
- Internally manages a **connection pool** so connections are reused across requests instead of opening a new TCP connection every time.
- Does not connect immediately on import — connections are opened lazily when the first query runs.

---

## 3. `SessionLocal` (Session Factory)

```python
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False
)
```

- A `Session` is a unit-of-work workspace for a single request: it tracks staged objects (`add`, attribute edits, `delete`) and executes them on `commit()`.
- `SessionLocal` is a **factory**, not a single session. Calling `SessionLocal()` creates a fresh, isolated session for each incoming request (see [08-dependencies.md](./08-dependencies.md)).
- Key options:
  - `bind=engine`: attaches every new session to `engine`.
  - `autoflush=False`: prevents SQLAlchemy from automatically flushing pending changes to the DB before `SELECT` queries, giving you explicit control over when writes happen.
  - `expire_on_commit=False`: keeps object attributes (like `user.id` and `user.name`) accessible in memory after `db.commit()` without triggering extra lazy `SELECT` queries.

---

## 4. `Base` (Declarative Base)

```python
class Base(DeclarativeBase):
    pass
```

- The SQLAlchemy 2.0 base class inherited by every ORM model (`User`, `Post`, etc.).
- Automatically collects all table definitions, columns, constraints, and foreign keys into `Base.metadata`.
- Alembic reads `Base.metadata` (in [migrations/env.py](../migrations/env.py)) to detect schema differences and autogenerate migrations.

---

## Where `database.py` Is Used
- `core/dependencies.py`: imports `SessionLocal` to open and close a session per request.
- `models/user.py` and `models/post.py`: inherit from `Base`.
- `repositories/generic_repository.py`: imports `Base` to constrain `TypeVar("T", bound=Base)`.
- `migrations/env.py`: imports `Base` and `DATABASE_URL`.
- `tests/conftest.py`: imports `DATABASE_URL` to verify the test database is separate from development.
