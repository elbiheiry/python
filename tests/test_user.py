
def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_create_user(client):
    user_data = {
        "name": "Mohamed",
        "email": "mohamed@example.com",
        "age": 35,
        "gender": "male"
    }

    response = client.post("/users", json=user_data)

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "Mohamed"
    assert data["email"] == "mohamed@example.com"
    assert data["age"] == 35
    assert data["gender"] == "male"
    assert "id" in data

def test_create_user_with_invalid_data(client):
    user_data = {
        "name": "Mo",
        "email": "invalid-email",
        "age": 15,
        "gender": "unknown"
    }

    response = client.post("/users", json=user_data)

    assert response.status_code == 422

    data = response.json()

    assert data["success"] is False
    assert data["message"] == "Validation failed"
    assert len(data["errors"]) == 4

def test_get_non_existing_user(client):
    response = client.get("/users/999")

    assert response.status_code == 404
    assert response.json()["success"] is False
    assert response.json()["message"] == "User not found"

def test_update_user(client):
    user_data = {
        "name": "Mohamed",
        "email": "mohamed@example.com",
        "age": 35,
        "gender": "male"
    }

    create_response = client.post("/users", json=user_data)
    user_id = create_response.json()["id"]

    updated_data = {
        "name": "Ahmed",
        "email": "ahmed@example.com",
        "age": 30,
        "gender": "male"
    }

    response = client.put(f"/users/{user_id}", json=updated_data)

    assert response.status_code == 200
    assert response.json()["name"] == "Ahmed"
    assert response.json()["email"] == "ahmed@example.com"
    assert response.json()["age"] == 30


def test_delete_user(client):
    user_data = {
        "name": "Mohamed",
        "email": "mohamed@example.com",
        "age": 35,
        "gender": "male"
    }

    create_response = client.post("/users", json=user_data)
    user_id = create_response.json()["id"]

    delete_response = client.delete(f"/users/{user_id}")

    assert delete_response.status_code == 204
    assert delete_response.content == b""

    get_response = client.get(f"/users/{user_id}")

    assert get_response.status_code == 404
    assert get_response.json()["success"] is False
    assert get_response.json()["message"] == "User not found"

def test_get_users(client):
    users_data = [
        {
            "name": "Mohamed",
            "email": "mohamed@example.com",
            "age": 35,
            "gender": "male"
        },
        {
            "name": "Ahmed",
            "email": "ahmed@example.com",
            "age": 30,
            "gender": "male"
        }
    ]

    for user_data in users_data:
        client.post("/users", json=user_data)

    response = client.get("/users")

    assert response.status_code == 200

    response_data = response.json()
    data = response_data["data"]

    assert response_data["success"] is True
    assert len(data) == 2
    assert data[0]["name"] == "Mohamed"
    assert data[1]["name"] == "Ahmed"
    assert response_data["pagination"]["total_items"] == 2
    assert response_data["pagination"]["page"] == 1
    assert response_data["pagination"]["total_pages"] == 1
    assert response_data["pagination"]["has_next"] is False
    assert response_data["pagination"]["has_previous"] is False

def test_search_users(client):
    users_data = [
        {
            "name": "Mohamed",
            "email": "mohamed@example.com",
            "age": 35,
            "gender": "male"
        },
        {
            "name": "Ahmed",
            "email": "ahmed@example.com",
            "age": 30,
            "gender": "male"
        }
    ]

    for user_data in users_data:
        client.post("/users", json=user_data)

    response = client.get("/users/search?name=MOH")

    assert response.status_code == 200

    response_data = response.json()
    data = response_data["data"]

    assert response_data["success"] is True
    assert len(data) == 1
    assert data[0]["name"] == "Mohamed"
    assert response_data["pagination"]["total_items"] == 1
    assert response_data["pagination"]["page"] == 1
    assert response_data["pagination"]["total_pages"] == 1

def test_update_non_existing_user(client):
    updated_data = {
        "name": "Mohamed",
        "email": "mohamed@example.com",
        "age": 35,
        "gender": "male"
    }

    response = client.put("/users/999", json=updated_data)

    assert response.status_code == 404
    assert response.json()["success"] is False
    assert response.json()["message"] == "User not found"


def test_get_users_pagination_across_multiple_pages(client):
    users = [
        ("Mohamed", "mohamed@example.com"),
        ("Ahmed", "ahmed@example.com"),
        ("Omar", "omar@example.com"),
        ("Mona", "mona@example.com"),
        ("Sara", "sara@example.com"),
    ]

    for name, email in users:
        client.post(
            "/users",
            json={"name": name, "email": email, "age": 30, "gender": "male"},
        )

    first_page = client.get("/users?page=1&page_size=2").json()
    second_page = client.get("/users?page=2&page_size=2").json()
    last_page = client.get("/users?page=3&page_size=2").json()

    assert [user["name"] for user in first_page["data"]] == ["Mohamed", "Ahmed"]
    assert [user["name"] for user in second_page["data"]] == ["Omar", "Mona"]
    assert [user["name"] for user in last_page["data"]] == ["Sara"]

    assert first_page["pagination"] == {
        "page": 1,
        "page_size": 2,
        "total_items": 5,
        "total_pages": 3,
        "has_next": True,
        "has_previous": False,
    }
    assert second_page["pagination"]["has_next"] is True
    assert second_page["pagination"]["has_previous"] is True
    assert last_page["pagination"]["has_next"] is False
    assert last_page["pagination"]["has_previous"] is True


def test_search_users_pagination(client):
    users = [
        ("Mohamed Ali", "mohamed.ali@example.com"),
        ("Mohamed Samir", "mohamed.samir@example.com"),
        ("Mohamed Adel", "mohamed.adel@example.com"),
        ("Ahmed Hassan", "ahmed.hassan@example.com"),
    ]

    for name, email in users:
        client.post(
            "/users",
            json={"name": name, "email": email, "age": 30, "gender": "male"},
        )

    response = client.get("/users/search?name=MOHAMED&page=2&page_size=2")

    assert response.status_code == 200
    data = response.json()

    assert [user["name"] for user in data["data"]] == ["Mohamed Adel"]
    assert data["pagination"]["total_items"] == 3
    assert data["pagination"]["page"] == 2
    assert data["pagination"]["page_size"] == 2
    assert data["pagination"]["total_pages"] == 2
    assert data["pagination"]["has_next"] is False
    assert data["pagination"]["has_previous"] is True


def test_get_users_page_out_of_range_returns_empty_data(client):
    client.post(
        "/users",
        json={
            "name": "Mohamed",
            "email": "mohamed@example.com",
            "age": 35,
            "gender": "male",
        },
    )

    response = client.get("/users?page=2&page_size=1")

    assert response.status_code == 200
    data = response.json()

    assert data["data"] == []
    assert data["pagination"]["total_items"] == 1
    assert data["pagination"]["total_pages"] == 1
    assert data["pagination"]["has_next"] is False
    assert data["pagination"]["has_previous"] is True


def test_get_users_rejects_invalid_pagination_parameters(client):
    invalid_queries = [
        "/users?page=0",
        "/users?page_size=0",
        "/users?page_size=101",
    ]

    for query in invalid_queries:
        response = client.get(query)
        assert response.status_code == 422



def test_get_users_avoids_n_plus_one_queries(client, test_session_local):
    from sqlalchemy import event

    for index in range(5):
        user_response = client.post(
            "/users",
            json={
                "name": f"User {["Alpha", "Bravo", "Charlie", "Delta", "Echo"][index]}",
                "email": f"user{index}@example.com",
                "age": 30,
                "gender": "male",
            },
        )
        assert user_response.status_code == 201
        user_id = user_response.json()["id"]
        post_response = client.post(
            "/posts",
            json={
                "title": f"Post {["Alpha", "Bravo", "Charlie", "Delta", "Echo"][index]}",
                "content": "Post content",
                "user_id": user_id,
            },
        )
        assert post_response.status_code == 201

    statements = []

    def count_selects(conn, cursor, statement, parameters, context, executemany):
        if statement.lstrip().upper().startswith("SELECT"):
            statements.append(statement)

    engine = test_session_local.kw["bind"]
    event.listen(engine, "before_cursor_execute", count_selects)
    try:
        response = client.get("/users")
    finally:
        event.remove(engine, "before_cursor_execute", count_selects)

    assert response.status_code == 200
    assert len(response.json()["data"]) == 5
    assert all(len(user["posts"]) == 1 for user in response.json()["data"])
    # One query for users, one for their posts, and one for the total count.
    assert len(statements) == 3


def test_search_users_avoids_n_plus_one_queries(client, test_session_local):
    from sqlalchemy import event

    for index in range(5):
        user_response = client.post(
            "/users",
            json={
                "name": f"Matching User {["Alpha", "Bravo", "Charlie", "Delta", "Echo"][index]}",
                "email": f"matching{index}@example.com",
                "age": 30,
                "gender": "male",
            },
        )
        assert user_response.status_code == 201
        user_id = user_response.json()["id"]
        post_response = client.post(
            "/posts",
            json={
                "title": f"Post {["Alpha", "Bravo", "Charlie", "Delta", "Echo"][index]}",
                "content": "Post content",
                "user_id": user_id,
            },
        )
        assert post_response.status_code == 201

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
    assert all(len(user["posts"]) == 1 for user in response.json()["data"])
    # Query count stays constant as the number of matching users grows.
    assert len(statements) == 3
