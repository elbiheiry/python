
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
