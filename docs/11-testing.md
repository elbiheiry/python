# 11 — Automated Testing (`tests/`)

Source files:
- [tests/conftest.py](../tests/conftest.py)
- [tests/test_user.py](../tests/test_user.py)

The test suite uses **pytest** with FastAPI's **`TestClient`** to run real **integration tests** against a **dedicated PostgreSQL test database** (`fde_journey_test`). Every test exercises the full stack: Route -> Validation -> DI -> Service -> Repository -> SQLAlchemy -> Alembic migrations -> Exception Handlers.

---

## 1. Test Configuration (`tests/conftest.py`)

`pytest` automatically discovers fixtures defined in `conftest.py` and makes them available to all test files in `tests/`.

### A) `test_session_local` (`scope="session"`)

Runs **once** per test session so the engine and Alembic migrations are not repeated before every single test.

**Steps:**

1. **Validate `TEST_DATABASE_URL` is configured:**
   ```python
   test_database_url = os.getenv("TEST_DATABASE_URL")
   if not test_database_url:
       pytest.fail("TEST_DATABASE_URL is not configured. ...")
   ```
   Fails fast with a clear setup instruction if missing.

2. **Safety guard against wiping the development DB:**
   ```python
   development_url = make_url(DATABASE_URL)
   testing_url = make_url(test_database_url)

   if (
       development_url.host == testing_url.host
       and development_url.port == testing_url.port
       and development_url.database == testing_url.database
   ):
       pytest.fail("TEST_DATABASE_URL must point to a separate database, ...")
   ```
   Prevents accidental data loss because the `client` fixture clears the `users` table before every test.

3. **Run Alembic migrations programmatically on the test DB:**
   ```python
   alembic_ini = Path(__file__).resolve().parents[1] / "alembic.ini"
   alembic_cfg = Config(str(alembic_ini))

   previous_alembic_url = os.environ.get("ALEMBIC_DATABASE_URL")
   os.environ["ALEMBIC_DATABASE_URL"] = test_database_url

   try:
       command.upgrade(alembic_cfg, "head")
   finally:
       if previous_alembic_url is None:
           os.environ.pop("ALEMBIC_DATABASE_URL", None)
       else:
           os.environ["ALEMBIC_DATABASE_URL"] = previous_alembic_url
   ```
   - `Path(__file__).resolve().parents[1]` resolves cleanly to the `day01/` root directory.
   - Temporarily overrides `ALEMBIC_DATABASE_URL` so `migrations/env.py` upgrades the test database using the exact same migrations as dev/prod.
   - The `finally` block always restores the original environment state.

4. **Create `test_engine` and `TestSessionLocal`, then dispose on teardown:**
   ```python
   test_engine = create_engine(test_database_url)
   TestSessionLocal = sessionmaker(
       bind=test_engine,
       autoflush=False,
       expire_on_commit=False
   )

   yield TestSessionLocal

   test_engine.dispose()
   ```
   Closes all pooled DB connections cleanly after the last test completes.

---

### B) `client` (default `scope="function"`)

Runs **around every individual test** to guarantee full isolation:

1. **Reset the `users` table before each test:**
   ```python
   with test_session_local() as db:
       db.execute(delete(User))
       db.commit()
   ```
   Because `posts.user_id` has `ON DELETE CASCADE`, related posts are cleaned up automatically as well.

2. **Override `get_db` to point to the test database:**
   ```python
   def override_get_db():
       with test_session_local() as db:
           yield db

   original_overrides = app.dependency_overrides.copy()
   app.dependency_overrides[get_db] = override_get_db
   ```
   Saves a copy of any existing overrides so they are cleanly restored after the test finishes.

3. **Yield `TestClient(app)` and restore overrides in `finally`:**
   ```python
   try:
       with TestClient(app) as test_client:
           yield test_client
   finally:
       app.dependency_overrides.clear()
       app.dependency_overrides.update(original_overrides)
   ```
   `TestClient` dispatches HTTP requests in-process without needing to start `uvicorn`.

---

## 2. Test Cases (`tests/test_user.py`)

| # | Test Function | What It Verifies | Expected Result |
|---:|---|---|---|
| 1 | `test_health_check` | `GET /health` | `200`, `{"status": "healthy"}` |
| 2 | `test_create_user` | Valid `POST /users` | `201`, returned fields match, `id` present |
| 3 | `test_create_user_with_invalid_data` | `POST /users` with 4 invalid fields (short `name`, bad `email`, `age < 18`, unknown `gender`) | `422`, `success: False`, `message: "Validation failed"`, `len(errors) == 4` |
| 4 | `test_get_non_existing_user` | `GET /users/999` | `404`, `success: False`, `message: "User not found"` |
| 5 | `test_update_user` | Create user then `PUT /users/{id}` | `200`, updated `name`, `email`, `age` |
| 6 | `test_delete_user` | Create -> `DELETE /users/{id}` -> `GET /users/{id}` | `204` with empty body (`b""`), then `404` on follow-up `GET` |
| 7 | `test_get_users` | Create 2 users then `GET /users` | `200`, list of length 2 matching inserted users |
| 8 | `test_search_users` | Create `"Mohamed"` and `"Ahmed"`, then `GET /users/search?name=MOH` | `200`, 1 match (`"Mohamed"`) — verifies case-insensitive search and `/search` route ordering |
| 9 | `test_update_non_existing_user` | `PUT /users/999` | `404`, `success: False`, `message: "User not found"` |

---

## 3. Running Tests

```powershell
# Run all tests
pytest

# Verbose output (prints every test name and status)
pytest -v

# Run a single test by name
pytest tests/test_user.py -k test_search_users
```

---

## Suggested Tests to Add Next
- `test_create_user_with_number_in_name`: covers the custom `validate_name` rule (`"Mohamed1"` -> `422`).
- `test_delete_non_existing_user`: verifies `DELETE /users/999` returns `404`.
- `test_search_users_empty_result`: verifies searching a non-matching name returns `200` and `[]`.
- `test_create_user_duplicate_email`: after adding an `IntegrityError` handler (`409 Conflict`).
- Fast unit tests for `UserService` using an in-memory fake implementing `IUserRepository` (no DB required).
