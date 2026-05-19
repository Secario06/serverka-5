def test_create_task_success(client):
    response = client.post(
        "/tasks",
        headers={"X-User-Id": "10"},
        json={
            "title": "Подготовить тесты",
            "description": "Написать интеграционные тесты",
            "status": "todo",
            "priority": 4,
        },
    )

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "title": "Подготовить тесты",
        "description": "Написать интеграционные тесты",
        "status": "todo",
        "priority": 4,
        "owner_id": 10,
    }


def test_title_too_short_returns_422(client):
    response = client.post(
        "/tasks",
        headers={"X-User-Id": "10"},
        json={"title": "ab", "status": "todo", "priority": 3},
    )

    assert response.status_code == 422


def test_missing_user_header_returns_401(client):
    response = client.get("/tasks")

    assert response.status_code == 401


def test_user_sees_only_own_tasks(client):
    client.post("/tasks", headers={"X-User-Id": "10"}, json={"title": "Task one", "priority": 1})
    client.post("/tasks", headers={"X-User-Id": "20"}, json={"title": "Task two", "priority": 1})

    response = client.get("/tasks", headers={"X-User-Id": "10"})

    assert response.status_code == 200
    assert [task["owner_id"] for task in response.json()] == [10]


def test_filter_tasks_by_status_and_min_priority(client):
    headers = {"X-User-Id": "10"}
    client.post("/tasks", headers=headers, json={"title": "Low todo", "status": "todo", "priority": 1})
    client.post("/tasks", headers=headers, json={"title": "High todo", "status": "todo", "priority": 5})
    client.post("/tasks", headers=headers, json={"title": "High done", "status": "done", "priority": 5})

    response = client.get("/tasks?status=todo&min_priority=3", headers=headers)

    assert response.status_code == 200
    assert [task["title"] for task in response.json()] == ["High todo"]


def test_update_task_status_success(client):
    created = client.post(
        "/tasks",
        headers={"X-User-Id": "10"},
        json={"title": "Finish task", "status": "todo", "priority": 4},
    ).json()

    response = client.patch(
        f"/tasks/{created['id']}/status",
        headers={"X-User-Id": "10"},
        json={"status": "done"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "done"


def test_foreign_or_missing_task_returns_404(client):
    created = client.post(
        "/tasks",
        headers={"X-User-Id": "10"},
        json={"title": "Private task", "priority": 4},
    ).json()

    foreign = client.get(f"/tasks/{created['id']}", headers={"X-User-Id": "20"})
    missing = client.get("/tasks/999", headers={"X-User-Id": "10"})

    assert foreign.status_code == 404
    assert missing.status_code == 404


def test_delete_task_success(client):
    created = client.post(
        "/tasks",
        headers={"X-User-Id": "10"},
        json={"title": "Delete task", "priority": 4},
    ).json()

    response = client.delete(f"/tasks/{created['id']}", headers={"X-User-Id": "10"})

    assert response.status_code == 204
    assert client.get(f"/tasks/{created['id']}", headers={"X-User-Id": "10"}).status_code == 404
