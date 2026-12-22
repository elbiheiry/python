import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete, create_engine
from sqlalchemy.orm import sessionmaker

from database import Base, DATABASE_URL
from models.user import User
from main import app
from repositories import user_repository


@pytest.fixture(scope="session")
def test_session_local():
    test_database_url = os.getenv("TEST_DATABASE_URL")

    if not test_database_url:
        pytest.fail(
            "TEST_DATABASE_URL is not configured. "
            "Create a separate PostgreSQL database named fde_journey_test "
            "and add its connection URL to your .env file."
        )

    if test_database_url == DATABASE_URL:
        pytest.fail(
            "TEST_DATABASE_URL must point to a separate database, "
            "not the development database."
        )

    test_engine = create_engine(test_database_url)

    Base.metadata.create_all(bind=test_engine)

    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        expire_on_commit=False
    )

    yield TestSessionLocal

    test_engine.dispose()


@pytest.fixture
def client(monkeypatch, test_session_local):
    monkeypatch.setattr(
        user_repository,
        "SessionLocal",
        test_session_local
    )

    with test_session_local() as db:
        db.execute(delete(User))
        db.commit()

    with TestClient(app) as test_client:
        yield test_client
