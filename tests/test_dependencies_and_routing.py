def test_users_me_returns_current_user(client):
    response = client.get("/users/me", headers={"X-User-Id": "10", "X-User-Role": "admin"})

    assert response.status_code == 200
    assert response.json() == {"id": 10, "role": "admin"}


def test_user_without_id_header_gets_401(client):
    response = client.get("/users/me")

    assert response.status_code == 401


def test_regular_user_gets_403_for_admin_stats(client):
    response = client.get("/admin/stats", headers={"X-User-Id": "10", "X-User-Role": "user"})

    assert response.status_code == 403


def test_admin_gets_stats_for_all_tasks(client):
    client.post("/tasks", headers={"X-User-Id": "10"}, json={"title": "Todo one", "status": "todo", "priority": 1})
    client.post("/tasks", headers={"X-User-Id": "20"}, json={"title": "Progress", "status": "in_progress", "priority": 2})
    client.post("/tasks", headers={"X-User-Id": "30"}, json={"title": "Done one", "status": "done", "priority": 3})

    response = client.get("/admin/stats", headers={"X-User-Id": "99", "X-User-Role": "admin"})

    assert response.status_code == 200
    assert response.json() == {
        "total_tasks": 3,
        "by_status": {"todo": 1, "in_progress": 1, "done": 1},
    }


def test_regular_user_cannot_delete_foreign_task_via_tasks(client):
    created = client.post(
        "/tasks",
        headers={"X-User-Id": "10"},
        json={"title": "Private task", "priority": 4},
    ).json()

    response = client.delete(f"/tasks/{created['id']}", headers={"X-User-Id": "20"})

    assert response.status_code == 404
    assert client.get(f"/tasks/{created['id']}", headers={"X-User-Id": "10"}).status_code == 200


def test_admin_can_delete_foreign_task_via_admin_route(client):
    created = client.post(
        "/tasks",
        headers={"X-User-Id": "10"},
        json={"title": "Someone else's task", "priority": 4},
    ).json()

    response = client.delete(
        f"/admin/tasks/{created['id']}",
        headers={"X-User-Id": "99", "X-User-Role": "admin"},
    )

    assert response.status_code == 204
    assert client.get(f"/tasks/{created['id']}", headers={"X-User-Id": "10"}).status_code == 404


def test_swagger_tags_include_tasks_users_and_admin(client):
    response = client.get("/openapi.json")

    tags = {
        tag
        for path_data in response.json()["paths"].values()
        for method_data in path_data.values()
        for tag in method_data.get("tags", [])
    }
    assert {"tasks", "users", "admin"}.issubset(tags)


def test_health_route(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
