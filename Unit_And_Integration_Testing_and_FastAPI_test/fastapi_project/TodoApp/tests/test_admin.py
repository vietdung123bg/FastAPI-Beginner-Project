from .test_utils import *
from ..routers.admin import get_db, get_current_user
from fastapi import status
from ..models import Todos

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user

def test_admin_read_all_authentication(test_todo):
    response = client_to_test.get("/admin/todos/")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == [{"completed": False, "title": "Learn to code!",
                                "description": "Learn to code everyday to get new job with higher salary",
                                "id": 1, "priority": 1, "owner_id": 1}]

def test_admin_delete_todo(test_todo):
    db = TestingSessionLocal()
    todo = db.query(Todos).filter(Todos.id == test_todo.id).first()
    print("Todo to deleted: ", todo)

    response = client_to_test.delete(f"/admin/todos/1")
    todo = db.query(Todos).filter(Todos.id == test_todo.id).first()
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert todo is None

def test_admin_delete_todo_not_found(test_todo):
    response = client_to_test.delete(f"/admin/todos/9999")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail":"Todo not found"}