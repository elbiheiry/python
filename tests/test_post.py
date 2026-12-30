def create_user(client, name="Mohamed", email="mohamed@example.com", age=35, gender="male"):
    response = client.post(
        "/users",
        json={
            "name": name,
            "email": email,
            "age": age,
            "gender": gender,
        },
    )
    assert response.status_code == 201
    return response.json()


def create_post(client, user_id, title="First Post", content="Hello world"):
    response = client.post(
        "/posts",
        json={
            "title": title,
            "content": content,
            "user_id": user_id,
        },
    )
    assert response.status_code == 201
    return response.json()


def test_create_post(client):
    user = create_user(client)

    post_data = {
        "title": "My First Post",
        "content": "This is the post content",
        "user_id": user["id"],
    }

    response = client.post("/posts", json=post_data)

    assert response.status_code == 201

    data = response.json()

    assert "id" in data
    assert data["title"] == "My First Post"
    assert data["content"] == "This is the post content"
    assert data["user"]["id"] == user["id"]
    assert data["user"]["name"] == "Mohamed"
    assert data["user"]["email"] == "mohamed@example.com"


def test_create_post_with_non_existing_user(client):
    post_data = {
        "title": "Orphan Post",
        "content": "No valid owner",
        "user_id": 999,
    }

    response = client.post("/posts", json=post_data)

    assert response.status_code == 404
    assert response.json()["success"] is False
    assert response.json()["message"] == "User not found"


def test_create_post_with_invalid_data(client):
    post_data = {
        "title": "A1",
        "content": "Hi",
        "user_id": 0,
    }

    response = client.post("/posts", json=post_data)

    assert response.status_code == 422

    data = response.json()

    assert data["success"] is False
    assert data["message"] == "Validation failed"
    assert len(data["errors"]) == 3


def test_create_post_with_number_in_title(client):
    user = create_user(client)

    post_data = {
        "title": "Post 123",
        "content": "Valid content",
        "user_id": user["id"],
    }

    response = client.post("/posts", json=post_data)

    assert response.status_code == 422
    assert response.json()["success"] is False
    assert response.json()["message"] == "Validation failed"


def test_get_posts(client):
    user = create_user(client)
    create_post(client, user["id"], title="First Post", content="First content")
    create_post(client, user["id"], title="Second Post", content="Second content")

    response = client.get("/posts")

    assert response.status_code == 200
    response_data = response.json()
    data = response_data["data"]

    assert response_data["success"] is True
    assert len(data) == 2
    assert data[0]["title"] == "First Post"
    assert data[1]["title"] == "Second Post"
    assert response_data["pagination"]["total_items"] == 2
    assert response_data["pagination"]["page"] == 1
    assert response_data["pagination"]["total_pages"] == 1
    assert response_data["pagination"]["has_next"] is False
    assert response_data["pagination"]["has_previous"] is False


def test_get_post(client):
    user = create_user(client)
    created = create_post(client, user["id"])

    response = client.get(f"/posts/{created['id']}")

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == created["id"]
    assert data["title"] == "First Post"
    assert data["content"] == "Hello world"
    assert data["user"]["id"] == user["id"]


def test_get_non_existing_post(client):
    response = client.get("/posts/999")

    assert response.status_code == 404
    assert response.json()["success"] is False
    assert response.json()["message"] == "Post not found"


def test_get_post_with_author(client):
    user = create_user(client)
    created = create_post(client, user["id"])

    response = client.get(f"/posts/{created['id']}/author")

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == created["id"]
    assert data["user"]["id"] == user["id"]
    assert data["user"]["name"] == "Mohamed"
    assert data["user"]["email"] == "mohamed@example.com"


def test_get_non_existing_post_with_author(client):
    response = client.get("/posts/999/author")

    assert response.status_code == 404
    assert response.json()["success"] is False
    assert response.json()["message"] == "Post not found"


def test_search_posts(client):
    user = create_user(client)
    create_post(client, user["id"], title="FastAPI Guide", content="Learn FastAPI")
    create_post(client, user["id"], title="SQLAlchemy Basics", content="Learn ORM")

    response = client.get("/posts/search?title=FAST")

    assert response.status_code == 200
    response_data = response.json()
    data = response_data["data"]

    assert response_data["success"] is True
    assert len(data) == 1
    assert data[0]["title"] == "FastAPI Guide"
    assert response_data["pagination"]["total_items"] == 1
    assert response_data["pagination"]["page"] == 1
    assert response_data["pagination"]["total_pages"] == 1


def test_update_post_without_user_id_keeps_existing_author(client):
    user = create_user(client)
    created = create_post(client, user["id"])

    response = client.patch(
        f"/posts/{created['id']}",
        json={
            "title": "Updated Title",
            "content": "Updated content",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Title"
    assert data["content"] == "Updated content"
    assert data["user"]["id"] == user["id"]


def test_update_post_with_user_id_changes_author(client):
    user1 = create_user(client, name="Mohamed", email="mohamed@example.com")
    user2 = create_user(client, name="Ahmed", email="ahmed@example.com")
    created = create_post(client, user1["id"])

    response = client.patch(
        f"/posts/{created['id']}",
        json={"user_id": user2["id"]},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "First Post"
    assert data["content"] == "Hello world"
    assert data["user"]["id"] == user2["id"]
    assert data["user"]["name"] == "Ahmed"


def test_update_post_with_empty_payload(client):
    user = create_user(client)
    created = create_post(client, user["id"])

    response = client.patch(f"/posts/{created['id']}", json={})

    assert response.status_code == 422
    assert response.json()["success"] is False
    assert response.json()["message"] == "At least one field must be provided"


def test_update_post_with_null_user_id(client):
    user = create_user(client)
    created = create_post(client, user["id"])

    response = client.patch(
        f"/posts/{created['id']}",
        json={"user_id": None},
    )

    assert response.status_code == 422
    assert response.json()["success"] is False
    assert response.json()["message"] == "user_id cannot be null"


def test_update_post_with_non_existing_user_id(client):
    user = create_user(client)
    created = create_post(client, user["id"])

    response = client.patch(
        f"/posts/{created['id']}",
        json={"user_id": 999},
    )

    assert response.status_code == 404
    assert response.json()["success"] is False
    assert response.json()["message"] == "User not found"


def test_update_non_existing_post(client):
    response = client.patch(
        "/posts/999",
        json={"title": "Updated Title"},
    )

    assert response.status_code == 404
    assert response.json()["success"] is False
    assert response.json()["message"] == "Post not found"


def test_delete_post(client):
    user = create_user(client)
    created = create_post(client, user["id"])

    delete_response = client.delete(f"/posts/{created['id']}")

    assert delete_response.status_code == 204
    assert delete_response.content == b""

    get_response = client.get(f"/posts/{created['id']}")

    assert get_response.status_code == 404
    assert get_response.json()["success"] is False
    assert get_response.json()["message"] == "Post not found"


def test_delete_non_existing_post(client):
    response = client.delete("/posts/999")

    assert response.status_code == 404
    assert response.json()["success"] is False
    assert response.json()["message"] == "Post not found"
