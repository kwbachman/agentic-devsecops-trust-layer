import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_tasks() -> None:
    """Reset task store between tests."""
    import app.routes.tasks as tasks_module
    tasks_module._tasks.clear()
    tasks_module._next_id = 1


def test_list_tasks_empty() -> None:
    response = client.get("/tasks/")
    assert response.status_code == 200
    assert response.json() == []


def test_create_task() -> None:
    response = client.post("/tasks/", json={"title": "Write pipeline"})
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Write pipeline"
    assert data["done"] is False
    assert data["id"] == 1


def test_get_task() -> None:
    client.post("/tasks/", json={"title": "First task"})
    response = client.get("/tasks/1")
    assert response.status_code == 200
    assert response.json()["title"] == "First task"


def test_get_task_not_found() -> None:
    response = client.get("/tasks/999")
    assert response.status_code == 404


def test_update_task_done() -> None:
    client.post("/tasks/", json={"title": "Do a thing"})
    response = client.patch("/tasks/1", json={"done": True})
    assert response.status_code == 200
    assert response.json()["done"] is True


def test_delete_task() -> None:
    client.post("/tasks/", json={"title": "Temporary"})
    response = client.delete("/tasks/1")
    assert response.status_code == 204
    assert client.get("/tasks/1").status_code == 404
