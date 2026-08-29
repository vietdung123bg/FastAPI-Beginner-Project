
from fastapi import APIRouter, Depends, HTTPException, Path, Request, status
from sqlalchemy.orm import Session
from typing import Annotated
from starlette import status
from pydantic import BaseModel, Field
from ..models import Todos
from ..database import SessionLocal
from .auth import get_current_user
from fastapi.templating import Jinja2Templates
# We then want to import something called redirect response, and that's what we're going to be doing when an authentication fails.
from starlette.responses import RedirectResponse

templates = Jinja2Templates(directory="TodoApp/templates")

router = APIRouter(
    prefix="/todos",
    tags=["todos"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

    # - Now the yield means only the code prior to and including the yield statement is executed before sending a response.
    # => def get_db():
    #     db = SessionLocal()
    #     try:
    #         yield db
    # - The code following the yield statement is executed after the response has been delivered.
    # => finally:
    #         db.close()
    # -> Now this makes fast API quicker because we can fetch information from a database, return it to the
    # client and then close off the connection to the database after. And it's extremely safe and pretty much
    # required in most applications to open up a database connection only for when you're using the database
    # and then close the connection after.

# We can replace Annotated[SessionLocal, Depends(get_db)] in read_all method by db_dependency
db_dependency = Annotated[SessionLocal, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]

##### Endpoints that do create, update, delete todo tasks
@router.get("/", status_code=status.HTTP_200_OK)
# - Depends is dependency injection
# This function relies on our DB opening up. We want to create a session and being able to then return that information back to us and then closing
# the session behind scenes.
# async def read_all(db: Annotated[Session, Depends(get_db)]):
async def read_all(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")
    #  We want to return all of our Todos
    return db.query(Todos).filter(Todos.owner_id == user.get('id')).all()

# - We set status_code=status.HTTP_200_OK => Get a 200 as long as no errors occur
@router.get("/todos/{todo_id}", status_code=status.HTTP_200_OK)
# - We might as well add some path parameter validation to this "todo_id".
# So here we can just say "todo_id" equals "Path()" from fast API.
# And inside here we want to add parentheses and now say greater than zero.
async def read_todo(user: user_dependency, db: db_dependency, todo_id: int = Path(gt = 0)):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")

    todo_model = db.query(Todos).filter(Todos.id == todo_id).filter(Todos.owner_id == user.get('id')).first()
    if todo_model is not None:
        return todo_model
    raise HTTPException(status_code=404, detail="Not Found")

# - SQL Alchemy will automatically ID for us when we define our ID as the primary key
# - When we pass in "todos" database, it'll automatically add the correct ID to the record when
# it's getting saved into the database.
class TodoRequest(BaseModel):
    title: str = Field(min_length=3)
    description: str = Field(min_length=3, max_length=100)
    priority: int = Field(gt=0, lt=6)
    completed: bool


# @router.post("/todos", status_code=status.HTTP_201_CREATED)
# async def create_todo(db: db_dependency, request: TodoRequest):
#     todo_model = Todos(**request.model_dump())
#
#     db.add(todo_model)
#     db.commit()
# - Create a new to do that takes a validation from a user .
@router.post("/todos", status_code=status.HTTP_201_CREATED)
async def create_todo(user: user_dependency, db: db_dependency, request: TodoRequest):
    # - user: user_dependency => user is going to have the information that's returned from our dependency injection
    # of our get current user.

    # We want to check is to just make sure that that user is valid.
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication Failed")
    todo_model = Todos(**request.model_dump(), owner_id=user.get("user_id"))
    db.add(todo_model)
    db.commit()


@router.put("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_todo(user: user_dependency, db: db_dependency, todo_request: TodoRequest, todo_id: int = Path(gt=0)):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")

    todo_model = db.query(Todos).filter(Todos.id == todo_id).filter(Todos.owner_id == user.get("id")).first()
    if todo_model is None:
        raise HTTPException(status_code=404, detail="Not Found")

    todo_model.title = todo_request.title
    todo_model.description = todo_request.description
    todo_model.priority = todo_request.priority
    todo_model.completed = todo_request.completed

    db.add(todo_model)
    db.commit()

@router.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(user: user_dependency, db: db_dependency, todo_id: int = Path(gt=0)):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")

    todo_model = db.query(Todos).filter(Todos.id == todo_id).filter(Todos.owner_id == user.get("id")).first()
    if todo_model is None:
        raise HTTPException(status_code=404, detail="Not Found")

    db.query(Todos).filter(Todos.id == todo_id).filter(Todos.owner_id == user.get("id")).delete()
    db.commit()

##### Endpoints that render pages parts
@router.get("/todo-page")
async def render_todo_page(request: Request, db: db_dependency):
    try:
        user = await get_current_user(request.cookies.get('access_token'))
        print(user)
        if user is None:
            return redirect_to_login()

        todos = db.query(Todos).filter(Todos.owner_id == user.get("id")).all()

        return templates.TemplateResponse("todo.html", {"request": request, "todos": todos, "user": user})
    except Exception as e:
        print(e)
        return redirect_to_login()

def redirect_to_login():
    redirect_response = RedirectResponse(url="/auth/login-page", status_code=status.HTTP_302_FOUND)
    redirect_response.delete_cookie("access_token")
    return redirect_response

@router.get("/add-todo-page")
async def render_add_todo_page(request: Request, db: db_dependency):
    try:
        user = await get_current_user(request.cookies.get('access_token'))
        if user is None:
            return redirect_to_login()

        return templates.TemplateResponse("add_todo.html", {"request": request, "user": user})
    except Exception as e:
        print(e)
        return redirect_to_login()

@router.get("/edit-todo-page/{todo_id}")
async def render_edit_todo_page(request: Request, todo_id: int, db: db_dependency):
    try:
        user = await get_current_user(request.cookies.get('access_token'))

        if user is None:
            return redirect_to_login()

        todo = db.query(Todos).filter(Todos.id == todo_id).first()

        return templates.TemplateResponse("edit-todo.html", {"request": Request, "todo": todo, "user": user})
    except Exception as e:
        print(e)
        return redirect_to_login()