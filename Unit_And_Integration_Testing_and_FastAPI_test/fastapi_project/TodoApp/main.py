from fastapi import FastAPI, Depends, HTTPException, Path
from .models import Base
from .database import engine
from .routers import auth, todos, admin, users

app = FastAPI()

# Create database with tables, this will happen automatically when we run the application.
Base.metadata.create_all(bind=engine)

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
