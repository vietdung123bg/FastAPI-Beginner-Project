from fastapi import FastAPI, Depends, HTTPException, Path
import models
from database import engine
from routers import auth, todos, admin, users

app = FastAPI()

# Create database with tables, this will happen automatically when we run the application.
models.Base.metadata.create_all(bind=engine)

# Import router from auth
app.include_router(auth.router)
app.include_router(todos.router)
app.include_router(admin.router)
app.include_router(users.router)
