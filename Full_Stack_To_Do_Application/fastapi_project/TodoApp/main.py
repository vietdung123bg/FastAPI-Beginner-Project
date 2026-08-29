from fastapi import FastAPI, Depends, HTTPException, Path, Request, status
from .models import Base
from .database import engine
from .routers import auth, todos, admin, users
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse

app = FastAPI()

# Create database with tables, this will happen automatically when we run the application.
Base.metadata.create_all(bind=engine)

## Set directory of templates
# templates = Jinja2Templates(directory="TodoApp/templates")

# Set directory of css, js files
app.mount("/static", StaticFiles(directory="TodoApp/static"), name="static")

# Create a endpoint which will allow us to open up HTML file.
@app.get("/")
def test(request: Request):
    # return templates.TemplateResponse("home.html", {"request": request})
    return RedirectResponse(url="/todos/todo-page", status_code=status.HTTP_302_FOUND)


# - Create a simple route here that just to check if the application is up and running.
# Now this is typically called a health check.
@app.get("/healthy")
def health_check():
    return {"status": "Healthy"}

# Import router from auth
app.include_router(auth.router)
app.include_router(todos.router)
app.include_router(admin.router)
app.include_router(users.router)
