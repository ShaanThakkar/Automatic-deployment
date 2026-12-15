import pytest
from fastapi.testclient import TestClient

from app.main import app, reset_db

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_db():
    """Runs before every test so each one starts with an empty list."""
    reset_db()


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Hello from the Sample To-Do API!"}


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_list_is_empty_at_start():
    response = client.get("/todos")
    assert response.status_code == 200
    assert response.json() == []


def test_create_todo():
    response = client.post("/todos", json={"title": "Learn CI/CD"})
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Learn CI/CD"
    assert data["done"] is False


def test_create_todo_with_empty_title_fails():
    response = client.post("/todos", json={"title": "   "})
    assert response.status_code == 400


def test_create_todo_without_title_fails():
    response = client.post("/todos", json={})
    assert response.status_code == 422  # FastAPI validation error


def test_get_todo():
    client.post("/todos", json={"title": "Write tests"})
    response = client.get("/todos/1")
    assert response.status_code == 200
    assert response.json()["title"] == "Write tests"


def test_get_missing_todo_returns_404():
    response = client.get("/todos/999")
    assert response.status_code == 404


def test_update_todo():
    client.post("/todos", json={"title": "Push to GitHub"})
    response = client.put("/todos/1", json={"title": "Push to GitHub", "done": True})
    assert response.status_code == 200
    assert response.json()["done"] is True


def test_delete_todo():
    client.post("/todos", json={"title": "Delete me"})
    response = client.delete("/todos/1")
    assert response.status_code == 204
    assert client.get("/todos/1").status_code == 404

def test_version():
    response = client.get("/version")
    assert response.status_code == 200
    assert response.json() == {"version": "1.0.0"}