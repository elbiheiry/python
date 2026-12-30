def register_user(client, name="Mohamed", email="mohamed@example.com", password="StrongPass123"):
    response = client.post(
        "/users",
        json={
            "name": name, "email": email, "age": 35, "gender": "male",
            "password": password,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def login(client, email="mohamed@example.com", password="StrongPass123"):
    response = client.post("/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def headers(token):
    return {"Authorization": f"Bearer {token}"}


def create_post(client, token, title="First Post", content="Hello world", extra=None):
    payload = {"title": title, "content": content}
    if extra:
        payload.update(extra)
    return client.post("/posts", json=payload, headers=headers(token))


def test_posts_endpoints_require_authentication(client):
    for response in [
        client.get("/posts"),
        client.get("/posts/search?title=test"),
        client.get("/posts/1"),
        client.get("/posts/1/author"),
        client.post("/posts", json={"title": "Valid title", "content": "Valid content"}),
    ]:
        assert response.status_code == 401


def test_create_post_assigns_authenticated_user_as_owner(client):
    register_user(client)
    token = login(client)
    response = create_post(client, token, title="My First Post", content="Post content")
    assert response.status_code == 201, response.text
    data = response.json()
    assert data["title"] == "My First Post"
    assert data["content"] == "Post content"
    assert data["user"]["email"] == "mohamed@example.com"


def test_create_post_ignores_client_supplied_user_id(client):
    register_user(client)
    register_user(client, name="Ahmed", email="ahmed@example.com")
    token = login(client)
    response = create_post(
        client, token, extra={"user_id": 2}
    )
    assert response.status_code == 201, response.text
    assert response.json()["user"]["email"] == "mohamed@example.com"


def test_create_post_with_invalid_data(client):
    register_user(client)
    token = login(client)
    response = client.post(
        "/posts",
        json={"title": "A1", "content": "Hi"},
        headers=headers(token),
    )
    assert response.status_code == 422
    assert response.json()["success"] is False
    assert response.json()["message"] == "Validation failed"


def test_create_post_with_number_in_title(client):
    register_user(client)
    token = login(client)
    response = create_post(client, token, title="Post 123")
    assert response.status_code == 422


def test_get_posts(client):
    register_user(client)
    token = login(client)
    create_post(client, token, title="First Post")
    create_post(client, token, title="Second Post", content="Second content")
    response = client.get("/posts", headers=headers(token))
    assert response.status_code == 200
    data = response.json()
    assert [item["title"] for item in data["data"]] == ["First Post", "Second Post"]
    assert data["pagination"]["total_items"] == 2


def test_get_post(client):
    register_user(client)
    token = login(client)
    created = create_post(client, token).json()
    response = client.get(f"/posts/{created['id']}", headers=headers(token))
    assert response.status_code == 200
    assert response.json()["user"]["email"] == "mohamed@example.com"


def test_get_non_existing_post(client):
    register_user(client)
    token = login(client)
    response = client.get("/posts/999", headers=headers(token))
    assert response.status_code == 404
    assert response.json()["message"] == "Post not found"


def test_get_post_with_author(client):
    register_user(client)
    token = login(client)
    created = create_post(client, token).json()
    response = client.get(f"/posts/{created['id']}/author", headers=headers(token))
    assert response.status_code == 200
    assert response.json()["user"]["email"] == "mohamed@example.com"


def test_get_non_existing_post_with_author(client):
    register_user(client)
    token = login(client)
    response = client.get("/posts/999/author", headers=headers(token))
    assert response.status_code == 404
    assert response.json()["message"] == "Post not found"


def test_search_posts(client):
    register_user(client)
    token = login(client)
    create_post(client, token, title="FastAPI Guide", content="Learn FastAPI")
    create_post(client, token, title="SQLAlchemy Basics", content="Learn ORM")
    response = client.get("/posts/search?title=FAST", headers=headers(token))
    assert response.status_code == 200
    data = response.json()
    assert [item["title"] for item in data["data"]] == ["FastAPI Guide"]
    assert data["pagination"]["total_items"] == 1


def test_owner_can_update_post(client):
    register_user(client)
    token = login(client)
    created = create_post(client, token).json()
    response = client.patch(
        f"/posts/{created['id']}",
        json={"title": "Updated Title", "content": "Updated content"},
        headers=headers(token),
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Updated Title"
    assert response.json()["user"]["email"] == "mohamed@example.com"


def test_another_user_cannot_update_post(client):
    register_user(client)
    register_user(client, name="Ahmed", email="ahmed@example.com")
    owner_token = login(client)
    other_token = login(client, email="ahmed@example.com")
    created = create_post(client, owner_token).json()
    response = client.patch(
        f"/posts/{created['id']}",
        json={"title": "Hijacked Title"},
        headers=headers(other_token),
    )
    assert response.status_code == 403
    assert response.json()["message"] == "You cannot modify this post"


def test_update_post_with_empty_payload(client):
    register_user(client)
    token = login(client)
    created = create_post(client, token).json()
    response = client.patch(
        f"/posts/{created['id']}", json={}, headers=headers(token)
    )
    assert response.status_code == 422
    assert response.json()["message"] == "At least one field must be provided"


def test_update_post_cannot_change_owner(client):
    register_user(client)
    register_user(client, name="Ahmed", email="ahmed@example.com")
    token = login(client)
    created = create_post(client, token).json()
    response = client.patch(
        f"/posts/{created['id']}",
        json={"user_id": 2},
        headers=headers(token),
    )
    assert response.status_code == 422
    assert response.json()["message"] == "At least one field must be provided"


def test_update_non_existing_post(client):
    register_user(client)
    token = login(client)
    response = client.patch(
        "/posts/999", json={"title": "Updated Title"}, headers=headers(token)
    )
    assert response.status_code == 404
    assert response.json()["message"] == "Post not found"


def test_owner_can_delete_post(client):
    register_user(client)
    token = login(client)
    created = create_post(client, token).json()
    response = client.delete(f"/posts/{created['id']}", headers=headers(token))
    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/posts/{created['id']}", headers=headers(token)).status_code == 404


def test_another_user_cannot_delete_post(client):
    register_user(client)
    register_user(client, name="Ahmed", email="ahmed@example.com")
    owner_token = login(client)
    other_token = login(client, email="ahmed@example.com")
    created = create_post(client, owner_token).json()
    response = client.delete(
        f"/posts/{created['id']}", headers=headers(other_token)
    )
    assert response.status_code == 403
    assert response.json()["message"] == "You cannot delete this post"


def test_delete_non_existing_post(client):
    register_user(client)
    token = login(client)
    response = client.delete("/posts/999", headers=headers(token))
    assert response.status_code == 404
    assert response.json()["message"] == "Post not found"


def test_get_posts_pagination_across_multiple_pages(client):
    register_user(client)
    token = login(client)
    titles = ["Post A", "Post B", "Post C", "Post D", "Post E"]
    for title in titles:
        assert create_post(client, token, title=title).status_code == 201
    first = client.get("/posts?page=1&page_size=2", headers=headers(token)).json()
    second = client.get("/posts?page=2&page_size=2", headers=headers(token)).json()
    last = client.get("/posts?page=3&page_size=2", headers=headers(token)).json()
    assert [item["title"] for item in first["data"]] == ["Post A", "Post B"]
    assert [item["title"] for item in second["data"]] == ["Post C", "Post D"]
    assert [item["title"] for item in last["data"]] == ["Post E"]
    assert first["pagination"] == {
        "page": 1, "page_size": 2, "total_items": 5, "total_pages": 3,
        "has_next": True, "has_previous": False,
    }


def test_search_posts_pagination(client):
    register_user(client)
    token = login(client)
    for title in ["FastAPI Guide One", "FastAPI Guide Two", "FastAPI Guide Three", "SQLAlchemy Basics"]:
        create_post(client, token, title=title)
    response = client.get(
        "/posts/search?title=FASTAPI&page=2&page_size=2", headers=headers(token)
    )
    data = response.json()
    assert response.status_code == 200
    assert [item["title"] for item in data["data"]] == ["FastAPI Guide Three"]
    assert data["pagination"]["total_items"] == 3
    assert data["pagination"]["total_pages"] == 2


def test_get_posts_page_out_of_range_returns_empty_data(client):
    register_user(client)
    token = login(client)
    create_post(client, token, title="Only Post")
    response = client.get("/posts?page=2&page_size=1", headers=headers(token))
    data = response.json()
    assert response.status_code == 200
    assert data["data"] == []
    assert data["pagination"]["total_items"] == 1
    assert data["pagination"]["has_previous"] is True


def test_get_posts_rejects_invalid_pagination_parameters(client):
    register_user(client)
    token = login(client)
    for query in ["/posts?page=0", "/posts?page_size=0", "/posts?page_size=101"]:
        assert client.get(query, headers=headers(token)).status_code == 422


def test_get_posts_avoids_n_plus_one_queries(client, test_session_local):
    from sqlalchemy import event

    tokens = []
    for index, suffix in enumerate(["Alpha", "Bravo", "Charlie", "Delta", "Echo"]):
        email = f"user{index}@example.com"
        register_user(client, name=f"User {suffix}", email=email)
        token = login(client, email=email)
        tokens.append(token)
        assert create_post(client, token, title=f"Post {suffix}").status_code == 201

    statements = []
    def count_selects(conn, cursor, statement, parameters, context, executemany):
        if statement.lstrip().upper().startswith("SELECT"):
            statements.append(statement)

    engine = test_session_local.kw["bind"]
    event.listen(engine, "before_cursor_execute", count_selects)
    try:
        response = client.get("/posts", headers=headers(tokens[0]))
    finally:
        event.remove(engine, "before_cursor_execute", count_selects)
    assert response.status_code == 200
    assert len(response.json()["data"]) == 5
    assert len(statements) == 4


def test_search_posts_avoids_n_plus_one_queries(client, test_session_local):
    from sqlalchemy import event

    token = None
    for index, suffix in enumerate(["Alpha", "Bravo", "Charlie", "Delta", "Echo"]):
        email = f"user{index}@example.com"
        register_user(client, name=f"User {suffix}", email=email)
        token = login(client, email=email)
        assert create_post(
            client, token, title=f"Matching Post {suffix}"
        ).status_code == 201

    statements = []
    def count_selects(conn, cursor, statement, parameters, context, executemany):
        if statement.lstrip().upper().startswith("SELECT"):
            statements.append(statement)

    engine = test_session_local.kw["bind"]
    event.listen(engine, "before_cursor_execute", count_selects)
    try:
        response = client.get("/posts/search?title=Matching", headers=headers(token))
    finally:
        event.remove(engine, "before_cursor_execute", count_selects)
    assert response.status_code == 200
    assert len(response.json()["data"]) == 5
    assert len(statements) == 4
