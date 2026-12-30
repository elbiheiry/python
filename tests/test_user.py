def register_user(client, name="Mohamed", email="mohamed@example.com", age=35, gender="male", password="StrongPass123"):
    response = client.post(
        "/users",
        json={
            "name": name,
            "email": email,
            "age": age,
            "gender": gender,
            "password": password,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def login(client, email="mohamed@example.com", password="StrongPass123"):
    response = client.post(
        "/auth/login",
        json={"email": email, "password": password},
    )
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_create_user(client):
    user = register_user(client)
    assert user["name"] == "Mohamed"
    assert user["email"] == "mohamed@example.com"
    assert user["age"] == 35
    assert user["gender"] == "male"
    assert "id" in user
    assert "password" not in user
    assert "password_hash" not in user


def test_create_user_with_invalid_data(client):
    response = client.post(
        "/users",
        json={
            "name": "Mo1",
            "email": "invalid-email",
            "age": 15,
            "gender": "unknown",
            "password": "StrongPass123",
        },
    )
    assert response.status_code == 422
    data = response.json()
    assert data["success"] is False
    assert data["message"] == "Validation failed"
    assert len(data["errors"]) == 4


def test_create_user_rejects_short_password(client):
    response = client.post(
        "/users",
        json={
            "name": "Mohamed",
            "email": "mohamed@example.com",
            "age": 35,
            "gender": "male",
            "password": "short",
        },
    )
    assert response.status_code == 422


def test_get_non_existing_user(client):
    response = client.get("/users/999")
    assert response.status_code == 404
    assert response.json()["message"] == "User not found"


def test_update_user(client):
    user = register_user(client)
    response = client.put(
        f"/users/{user['id']}",
        json={
            "name": "Ahmed",
            "email": "ahmed@example.com",
            "age": 30,
            "gender": "male",
        },
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Ahmed"
    assert response.json()["email"] == "ahmed@example.com"
    assert response.json()["age"] == 30


def test_delete_user(client):
    user = register_user(client)
    response = client.delete(f"/users/{user['id']}")
    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/users/{user['id']}").status_code == 404


def test_get_users_requires_authentication(client):
    response = client.get("/users")
    assert response.status_code == 401
    assert response.json()["success"] is False
    assert response.headers["www-authenticate"] == "Bearer"


def test_get_users(client):
    register_user(client)
    register_user(client, name="Ahmed", email="ahmed@example.com")
    token = login(client)
    response = client.get("/users", headers=auth_headers(token))
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert [item["name"] for item in data["data"]] == ["Mohamed", "Ahmed"]
    assert data["pagination"]["total_items"] == 2
    assert data["pagination"]["page"] == 1
    assert data["pagination"]["total_pages"] == 1
    assert data["pagination"]["has_next"] is False
    assert data["pagination"]["has_previous"] is False


def test_search_users(client):
    register_user(client)
    register_user(client, name="Ahmed", email="ahmed@example.com")
    response = client.get("/users/search?name=MOH")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert [item["name"] for item in data["data"]] == ["Mohamed"]
    assert data["pagination"]["total_items"] == 1


def test_update_non_existing_user(client):
    response = client.put(
        "/users/999",
        json={
            "name": "Mohamed",
            "email": "mohamed@example.com",
            "age": 35,
            "gender": "male",
        },
    )
    assert response.status_code == 404
    assert response.json()["message"] == "User not found"


def test_get_users_pagination_across_multiple_pages(client):
    names = [
        ("Mohamed", "mohamed@example.com"),
        ("Ahmed", "ahmed@example.com"),
        ("Omar", "omar@example.com"),
        ("Mona", "mona@example.com"),
        ("Sara", "sara@example.com"),
    ]
    for name, email in names:
        register_user(client, name=name, email=email)
    token = login(client)
    headers = auth_headers(token)

    first = client.get("/users?page=1&page_size=2", headers=headers).json()
    second = client.get("/users?page=2&page_size=2", headers=headers).json()
    last = client.get("/users?page=3&page_size=2", headers=headers).json()

    assert [item["name"] for item in first["data"]] == ["Mohamed", "Ahmed"]
    assert [item["name"] for item in second["data"]] == ["Omar", "Mona"]
    assert [item["name"] for item in last["data"]] == ["Sara"]
    assert first["pagination"] == {
        "page": 1, "page_size": 2, "total_items": 5, "total_pages": 3,
        "has_next": True, "has_previous": False,
    }
    assert second["pagination"]["has_next"] is True
    assert second["pagination"]["has_previous"] is True
    assert last["pagination"]["has_next"] is False
    assert last["pagination"]["has_previous"] is True


def test_search_users_pagination(client):
    for name, email in [
        ("Mohamed Ali", "mohamed.ali@example.com"),
        ("Mohamed Samir", "mohamed.samir@example.com"),
        ("Mohamed Adel", "mohamed.adel@example.com"),
        ("Ahmed Hassan", "ahmed.hassan@example.com"),
    ]:
        register_user(client, name=name, email=email)
    response = client.get("/users/search?name=MOHAMED&page=2&page_size=2")
    assert response.status_code == 200
    data = response.json()
    assert [item["name"] for item in data["data"]] == ["Mohamed Adel"]
    assert data["pagination"]["total_items"] == 3
    assert data["pagination"]["total_pages"] == 2
    assert data["pagination"]["has_previous"] is True


def test_get_users_page_out_of_range_returns_empty_data(client):
    register_user(client)
    token = login(client)
    response = client.get("/users?page=2&page_size=1", headers=auth_headers(token))
    assert response.status_code == 200
    data = response.json()
    assert data["data"] == []
    assert data["pagination"]["total_items"] == 1
    assert data["pagination"]["total_pages"] == 1
    assert data["pagination"]["has_next"] is False
    assert data["pagination"]["has_previous"] is True


def test_get_users_rejects_invalid_pagination_parameters(client):
    register_user(client)
    token = login(client)
    headers = auth_headers(token)
    for query in ["/users?page=0", "/users?page_size=0", "/users?page_size=101"]:
        assert client.get(query, headers=headers).status_code == 422


def test_get_users_avoids_n_plus_one_queries(client, test_session_local):
    from sqlalchemy import event

    names = ["Alpha", "Bravo", "Charlie", "Delta", "Echo"]
    token = None
    for index, name in enumerate(names):
        user = register_user(
            client, name=f"User {name}", email=f"user{index}@example.com"
        )
        if index == 0:
            token = login(client, email=f"user{index}@example.com")
        post = client.post(
            "/posts",
            json={"title": f"Post {name}", "content": "Post content"},
            headers=auth_headers(token if index == 0 else login(client, email=f"user{index}@example.com")),
        )
        assert post.status_code == 201

    statements = []
    def count_selects(conn, cursor, statement, parameters, context, executemany):
        if statement.lstrip().upper().startswith("SELECT"):
            statements.append(statement)

    engine = test_session_local.kw["bind"]
    event.listen(engine, "before_cursor_execute", count_selects)
    try:
        response = client.get("/users", headers=auth_headers(token))
    finally:
        event.remove(engine, "before_cursor_execute", count_selects)

    assert response.status_code == 200
    assert len(response.json()["data"]) == 5
    assert all(len(item["posts"]) == 1 for item in response.json()["data"])
    assert len(statements) == 3


def test_search_users_avoids_n_plus_one_queries(client, test_session_local):
    from sqlalchemy import event

    names = ["Alpha", "Bravo", "Charlie", "Delta", "Echo"]
    tokens = []
    for index, name in enumerate(names):
        email = f"matching{index}@example.com"
        register_user(client, name=f"Matching User {name}", email=email)
        token = login(client, email=email)
        tokens.append(token)
        response = client.post(
            "/posts",
            json={"title": f"Post {name}", "content": "Post content"},
            headers=auth_headers(token),
        )
        assert response.status_code == 201

    statements = []
    def count_selects(conn, cursor, statement, parameters, context, executemany):
        if statement.lstrip().upper().startswith("SELECT"):
            statements.append(statement)

    engine = test_session_local.kw["bind"]
    event.listen(engine, "before_cursor_execute", count_selects)
    try:
        response = client.get("/users/search?name=Matching")
    finally:
        event.remove(engine, "before_cursor_execute", count_selects)

    assert response.status_code == 200
    assert len(response.json()["data"]) == 5
    assert all(len(item["posts"]) == 1 for item in response.json()["data"])
    assert len(statements) == 3
