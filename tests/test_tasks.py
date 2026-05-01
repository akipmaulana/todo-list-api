import pytest


@pytest.fixture
def sample_task():
    return {
        "title": "Buy groceries",
        "description": "Milk, eggs, bread",
        "priority": "High",
        "status": "Pending",
        "category": "Personal",
    }


def test_create_task(client, auth_headers, sample_task):
    response = client.post("/tasks", json=sample_task, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == sample_task["title"]
    assert data["priority"] == "High"
    assert data["status"] == "Pending"
    assert "id" in data


def test_create_task_unauthenticated(client, sample_task):
    response = client.post("/tasks", json=sample_task)
    assert response.status_code == 401


def test_create_task_title_too_long(client, auth_headers):
    response = client.post(
        "/tasks",
        json={"title": "x" * 201},
        headers=auth_headers,
    )
    assert response.status_code == 422


def test_list_tasks(client, auth_headers, sample_task):
    client.post("/tasks", json=sample_task, headers=auth_headers)
    client.post("/tasks", json={**sample_task, "title": "Walk the dog"}, headers=auth_headers)

    response = client.get("/tasks", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2
    assert len(data["tasks"]) == 2
    assert data["page"] == 1


def test_list_tasks_pagination(client, auth_headers, sample_task):
    for i in range(5):
        client.post("/tasks", json={**sample_task, "title": f"Task {i}"}, headers=auth_headers)

    response = client.get("/tasks?page=1&limit=3", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 5
    assert len(data["tasks"]) == 3

    response2 = client.get("/tasks?page=2&limit=3", headers=auth_headers)
    assert len(response2.json()["tasks"]) == 2


def test_list_tasks_filter_by_status(client, auth_headers, sample_task):
    client.post("/tasks", json=sample_task, headers=auth_headers)
    client.post(
        "/tasks",
        json={**sample_task, "title": "Done task", "status": "Completed"},
        headers=auth_headers,
    )

    response = client.get("/tasks?status=Completed", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_list_tasks_search(client, auth_headers, sample_task):
    client.post("/tasks", json=sample_task, headers=auth_headers)
    client.post("/tasks", json={**sample_task, "title": "Walk the dog"}, headers=auth_headers)

    response = client.get("/tasks?search=groceries", headers=auth_headers)
    assert response.json()["total"] == 1


def test_get_task(client, auth_headers, sample_task):
    create_resp = client.post("/tasks", json=sample_task, headers=auth_headers)
    task_id = create_resp.json()["id"]

    response = client.get(f"/tasks/{task_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["id"] == task_id


def test_get_task_not_found(client, auth_headers):
    response = client.get("/tasks/99999", headers=auth_headers)
    assert response.status_code == 404


def test_update_task(client, auth_headers, sample_task):
    create_resp = client.post("/tasks", json=sample_task, headers=auth_headers)
    task_id = create_resp.json()["id"]

    response = client.put(
        f"/tasks/{task_id}",
        json={"status": "In Progress", "title": "Buy groceries updated"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "In Progress"
    assert data["title"] == "Buy groceries updated"


def test_update_task_not_found(client, auth_headers):
    response = client.put(
        "/tasks/99999",
        json={"title": "Ghost task"},
        headers=auth_headers,
    )
    assert response.status_code == 404


def test_delete_task(client, auth_headers, sample_task):
    create_resp = client.post("/tasks", json=sample_task, headers=auth_headers)
    task_id = create_resp.json()["id"]

    response = client.delete(f"/tasks/{task_id}", headers=auth_headers)
    assert response.status_code == 204

    get_resp = client.get(f"/tasks/{task_id}", headers=auth_headers)
    assert get_resp.status_code == 404


def test_delete_task_not_found(client, auth_headers):
    response = client.delete("/tasks/99999", headers=auth_headers)
    assert response.status_code == 404


def test_task_isolation_between_users(client, sample_task, auth_headers):
    # Create a task with the first user
    create_resp = client.post("/tasks", json=sample_task, headers=auth_headers)
    task_id = create_resp.json()["id"]

    # Register and login a second user
    client.post("/auth/register", json={"email": "other@example.com", "password": "password123"})
    login_resp = client.post("/auth/login", json={"email": "other@example.com", "password": "password123"})
    other_headers = {"Authorization": f"Bearer {login_resp.json()['access_token']}"}

    # Second user should not see the first user's task
    response = client.get(f"/tasks/{task_id}", headers=other_headers)
    assert response.status_code == 404
