from fastapi.testclient import TestClient
from fastapi import status
from .test_utils import *
from ..models import Todos

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user


def test_read_all_authenticate(test_todo):
    print("ACTIVE OVERRIDES:", client_to_test.app.dependency_overrides)
    response = client_to_test.get("/todos")
    print(response)
    assert response.status_code == status.HTTP_200_OK
    print(response.json())
    assert response.json() == [{"completed": False, "title": "Learn to code!",
                                "description": "Learn to code everyday to get new job with higher salary",
                                "id": 1, "priority": 1, "owner_id": 1}]

def test_read_one_authenticate(test_todo):
    response = client_to_test.get("/todos/todos/1")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"completed": False, "title": "Learn to code!",
                                "description": "Learn to code everyday to get new job with higher salary",
                                "id": 1, "priority": 1, "owner_id": 1}

def test_read_on_authenticate_not_found(test_todo):
    response = client_to_test.get("/todos/todos/9999")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": "Not Found Todos"}

def test_create_todo(test_todo):
    request_data = {
        "title": "New todo to test",
        "description": "New todo description test",
        "priority": 3,
        "completed": False
    }

    response = client_to_test.post("/todos/todos", json=request_data)
    assert response.status_code == status.HTTP_201_CREATED

    db = TestingSessionLocal()
    todo = db.query(Todos).filter(Todos.id == 2).first()
    assert todo.title == request_data.get("title")
    assert todo.description == request_data.get("description")
    assert todo.priority == request_data.get("priority")
    assert todo.completed == False

def test_update_todo(test_todo):
    request_data = {
        "title": "Change the title of the todo already saved",
        "description": "Update description",
        "priority": 3,
        "completed": False
    }

    response = client_to_test.put("/todos/todos/1", json=request_data)
    assert response.status_code == status.HTTP_204_NO_CONTENT

    db = TestingSessionLocal()
    todo_update_put = db.query(Todos).filter(Todos.id == 1).first()
    assert todo_update_put.title == request_data.get("title")
    assert todo_update_put.description == request_data.get("description")
    assert todo_update_put.priority == request_data.get("priority")
    assert todo_update_put.completed == False

def test_update_todo_not_found(test_todo):
    request_data = {
        "title": "Change the title of the todo already saved",
        "description": "Update description",
        "priority": 3,
        "completed": False
    }

    response = client_to_test.put("/todos/todos/999", json=request_data)
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": "Not Found"}

def test_delete_todo(test_todo):
    db = TestingSessionLocal()
    todo = db.query(Todos).filter(Todos.id == 1).first()
    print("test delete todo: ", todo)

    response = client_to_test.delete("/todos/todos/1")
    assert response.status_code == status.HTTP_204_NO_CONTENT

    todo = db.query(Todos).filter(Todos.id == 1).first()
    assert todo is None

def test_delete_todo_not_found(test_todo):
    response = client_to_test.delete("/todos/todos/9999")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": "Not Found"}