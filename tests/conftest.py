import pytest
from fastapi.testclient import TestClient
from main import app
from repositories import user_repository


@pytest.fixture
def client():
    user_repository.users.clear()
    user_repository.next_user_id = 1

    with TestClient(app) as test_client:
        yield test_client

    user_repository.users.clear()
    user_repository.next_user_id = 1