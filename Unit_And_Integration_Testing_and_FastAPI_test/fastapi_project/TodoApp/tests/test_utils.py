from sqlalchemy import create_engine, text
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker
from ..database import Base
from ..main import app
from ..routers.todos import  get_db, get_current_user
from fastapi.testclient import TestClient
from fastapi import status
import pytest
from ..models import Todos, Users
from ..routers.auth import bcrypt_context

SQLALCHEMY_DATABASE_URL = "sqlite:///./db_for_testing.db"

engine_test = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)

Base.metadata.drop_all(bind=engine_test)
Base.metadata.create_all(bind=engine_test)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

def override_get_current_user():
    return {"username": "test_user", "id": "1", "role":"admin"}


client_to_test = TestClient(app)


# - What we want to do is when this test is ran, we add an item to our database.
# We can then read to make sure that, hey, this API endpoint is working as we expect, and then we want
# the test to automatically delete the todos inside the database on runtime.
# - So when a test is ran for every single function, we want to add a to do, run whatever operation we need
# to run on it, and then delete everything from the database before the next test gets ran, because
# want to make sure that it's a clean database for every single function, because we want every testable
# function to be completely isolated from one another.
@pytest.fixture
def test_todo():
    todo = Todos(
        title = "Learn to code!",
        description = "Learn to code everyday to get new job with higher salary",
        priority = 5,
        completed = False,
        owner_id = 1
    )

    db = TestingSessionLocal()
    db.add(todo)
    db.commit()
    yield todo
    with engine_test.connect() as conn:
        conn.execute(text("DELETE FROM todos"))
        conn.commit()

@pytest.fixture
def test_user():
    user = Users(
        username = "test_user",
        email = "testuser@gmail.com",
        first_name = "test_user",
        last_name = "test_user",
        hashed_password = bcrypt_context.hash("testpassword"),
        role = "admin",
        phone_number = "919999999"
    )

    db = TestingSessionLocal()
    db.add(user)
    db.commit()
    yield user
    with engine_test.connect() as conn:
        conn.execute(text("DELETE FROM users"))
        conn.commit()