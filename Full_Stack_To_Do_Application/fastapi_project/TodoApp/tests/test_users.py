from .test_utils import *
from ..routers.users import get_current_user, get_db
from fastapi import status

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user

def test_return_user(test_user):
    response = client_to_test.get("/user")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["username"] == test_user.username
    assert response.json()["email"] == test_user.email
    assert response.json()["first_name"] == test_user.first_name
    assert response.json()["last_name"] == test_user.last_name
    assert response.json()["role"] == test_user.role
    assert response.json()["phone_number"] == test_user.phone_number

def test_change_password_success(test_user):
    response = client_to_test.put("/user/password", json={"password": "testpassword", "new_password": "newpassword"})
    assert response.status_code == status.HTTP_204_NO_CONTENT

# - Create test check to make sure that we are correctly responding with a 401
# unauthorized when an invalid password comes in.
def test_change_password_invalid_current_password(test_user):
    response = client_to_test.put("/user/password", json={"password": "test_wrong_password", "new_password": "newpassword"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json() == {"detail": "Incorrect password"}

def test_change_phone_number_success(test_user):
    response = client_to_test.put("/user/phone_number/2222222222")
    assert response.status_code == status.HTTP_204_NO_CONTENT