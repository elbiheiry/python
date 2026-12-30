import jwt
from sqlalchemy import select

from core.config import ALGORITHM, SECRET_KEY
from models.user import User


def register_user(client, email="mohamed@example.com", password="StrongPass123"):
    return client.post(
        "/users",
        json={
            "name": "Mohamed",
            "email": email,
            "age": 35,
            "gender": "male",
            "password": password,
        },
    )


def test_login_returns_bearer_access_token(client):
    assert register_user(client).status_code == 201
    response = client.post(
        "/auth/login",
        json={"email": "mohamed@example.com", "password": "StrongPass123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["token_type"] == "bearer"
    assert isinstance(data["access_token"], str)
    assert data["access_token"]


def test_registration_stores_password_hash_not_plain_password(client, test_session_local):
    assert register_user(client).status_code == 201
    with test_session_local() as db:
        user = db.scalars(
            select(User).where(User.email == "mohamed@example.com")
        ).one()
    assert user.password_hash
    assert user.password_hash != "StrongPass123"


def test_login_rejects_wrong_password(client):
    assert register_user(client).status_code == 201
    response = client.post(
        "/auth/login",
        json={"email": "mohamed@example.com", "password": "WrongPass123"},
    )
    assert response.status_code == 401
    assert response.json()["message"] == "Invalid email or password."


def test_login_rejects_unknown_email_with_same_error(client):
    response = client.post(
        "/auth/login",
        json={"email": "unknown@example.com", "password": "WrongPass123"},
    )
    assert response.status_code == 401
    assert response.json()["message"] == "Invalid email or password."


def test_login_rejects_invalid_payload(client):
    response = client.post(
        "/auth/login",
        json={"email": "not-an-email", "password": ""},
    )
    assert response.status_code == 422
    assert response.json()["message"] == "Validation failed"


def test_authenticated_request_accepts_valid_token(client):
    assert register_user(client).status_code == 201
    login_response = client.post(
        "/auth/login",
        json={"email": "mohamed@example.com", "password": "StrongPass123"},
    )
    token = login_response.json()["access_token"]
    response = client.get(
        "/users",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200


def test_protected_endpoint_rejects_missing_token(client):
    response = client.get("/posts")
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    assert response.json()["message"] == "Invalid or expired authentication token."


def test_protected_endpoint_rejects_malformed_token(client):
    response = client.get(
        "/posts",
        headers={"Authorization": "Bearer not-a-valid-jwt"},
    )
    assert response.status_code == 401
    assert response.json()["message"] == "Invalid or expired authentication token."


def test_protected_endpoint_rejects_expired_token(client):
    user = register_user(client).json()
    token = jwt.encode(
        {
            "sub": str(user["id"]),
            "iat": 1,
            "exp": 2,
            "type": "access",
        },
        SECRET_KEY,
        algorithm=ALGORITHM,
    )
    response = client.get(
        "/posts",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 401


def test_protected_endpoint_rejects_wrong_token_type(client):
    user = register_user(client).json()
    token = jwt.encode(
        {
            "sub": str(user["id"]),
            "type": "refresh",
        },
        SECRET_KEY,
        algorithm=ALGORITHM,
    )
    response = client.get(
        "/posts",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 401


def test_protected_endpoint_rejects_token_for_deleted_user(client):
    user = register_user(client).json()
    token_response = client.post(
        "/auth/login",
        json={"email": "mohamed@example.com", "password": "StrongPass123"},
    )
    token = token_response.json()["access_token"]
    assert client.delete(f"/users/{user['id']}").status_code == 204
    response = client.get(
        "/posts",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 401
