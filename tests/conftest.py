import os
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, delete
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from database import DATABASE_URL
from main import app
from models.user import User
from core.dependencies import get_db


@pytest.fixture(scope="session")
def test_session_local():
    test_database_url = os.getenv("TEST_DATABASE_URL")

    if not test_database_url:
        pytest.fail(
            "TEST_DATABASE_URL is not configured. "
            "Create a separate PostgreSQL database named fde_journey_test "
            "and add its connection URL to your .env file."
        )

    if not DATABASE_URL:
        pytest.fail("DATABASE_URL is not configured.")

    development_url = make_url(DATABASE_URL)
    testing_url = make_url(test_database_url)

    if (
        development_url.host == testing_url.host
        and development_url.port == testing_url.port
        and development_url.database == testing_url.database
    ):
        pytest.fail(
            "TEST_DATABASE_URL must point to a separate database, "
            "not the development database."
        )

    # Run the same migrations used by development and production.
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

    test_engine = create_engine(test_database_url)

    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        expire_on_commit=False
    )

    yield TestSessionLocal

    test_engine.dispose()


@pytest.fixture
def client(test_session_local):
    with test_session_local() as db:
        db.execute(delete(User))
        db.commit()

    def override_get_db():
        with test_session_local() as db:
            yield db

    original_overrides = app.dependency_overrides.copy()
    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(original_overrides)
