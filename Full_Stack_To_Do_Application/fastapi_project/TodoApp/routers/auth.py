# -  API router will allow us to be able to route from our main.py file to our auth.py file.
from datetime import timedelta, datetime, timezone
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session
from starlette import status
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import jwt, JWTError
from starlette.templating import Jinja2Templates

from ..database import SessionLocal
from ..models import Todos, Users
from fastapi.templating import Jinja2Templates


# - Instead of saying app = FastAPI(), we want to say router = APIRouter()
# app = FastAPI()


router = APIRouter(
    # - So what this is going to do is we are now going to divide our application with a new title of auth that
    # will show all the auth APIs and then each API endpoint within this auth dot py file is going to start
    # with slash auth.
    prefix="/auth",
    tags=["auth"],
)

# Bcrypt using for hash password
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# - In the header of every API endpoint we're going to be passing in this bearer token, which is a JWT,
# and we're just telling fastAPI to check the bearer token in the header for this JWT before we process the request.
# - We need to create a new dependency that each API endpoint will rely on.
# - tokenUrl = "auth/token" => When we check the header for our JWT, we are going to be looking in our OAuth2 Bearer token
# spot and we're going to validate against our "auth/token".
oauth2_bearer = OAuth2PasswordBearer(tokenUrl="/auth/token")

SECRET_KEY = "035f4ee85cd07055d78953566ba25d610b0983879209d61dca85f6ed324aae56"
ALGORITHM = "HS256"

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]
templates = Jinja2Templates(directory="TodoApp/templates")

class CreateUserRequest(BaseModel):
    username: str
    email: str
    first_name: str
    last_name: str
    password: str
    role: str
    phone_number: str

class Token(BaseModel):
    access_token: str
    token_type: str

def authenticate_user(username: str, password: str, db):
    try:
        user = db.query(Users).filter(Users.username == username).first()
        print(user)
        print(username)
        # Check if user have in database
        if not user:
            return None
        # Check if password of user is true or false
        if not bcrypt_context.verify(password, user.hashed_password):
            return None
        return user
    except Exception as e:
        print(e)
        return None

def create_access_token(username: str, user_id: int, role: str, express_delta_time: timedelta):
    # sub = subject claim
    encode = {"sub": username, "id": user_id, "role": role}
    expires = datetime.now(timezone.utc) + express_delta_time
    encode.update({"exp": expires})
    # Encode what in "encode" variable
    return jwt.encode(encode, algorithm=ALGORITHM, key=SECRET_KEY)

# - We'll create a function used as a way for other API endpoints to be able to verify the current user.
# - Each to do in the future that needs security. We are going to call this get current user first to verify the token that's
# getting passed in as the OAuth two bearer token in our client call.
async def get_current_user(token: Annotated[str, Depends(oauth2_bearer)]):
    try:
        # ======= Decode part =======
        # - We need our secret key and algorithm, because that's going to also check the authenticity of our token
        # because a user could just create a fake token. But they must know our secret key and our algorithm to
        # actually be able to create a fake token.
        payload = jwt.decode(token, key=SECRET_KEY, algorithms=ALGORITHM)
        username: str = payload.get("sub")
        user_id: int = payload.get("id")
        user_role: str = payload.get("role")
        if username is None or user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")
        return {'username': username, 'user_id': user_id, "role": user_role}
    except (Exception, JWTError) as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")


# - And instead of saying @app, we want to say at @router. That our auth.py file is a route instead of just the entire application.
# @app.get("/auth")
# - We can now go to our main.py file and make sure we include the auth dot pi file as a route of this fast API application.
# @router.get("/auth")
# async def get_user():
#     return {"username": "authenticated"}
@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_user(db: db_dependency, create_user_request: CreateUserRequest):
    create_user_model = Users(
        email=create_user_request.email,
        username=create_user_request.username,
        first_name=create_user_request.first_name,
        last_name=create_user_request.last_name,
        role=create_user_request.role,
        phone_number=create_user_request.phone_number,
        hashed_password=bcrypt_context.hash(create_user_request.password),
        is_active=True,
    )

    # Save user to database
    db.add(create_user_model)
    db.commit()
    db.refresh(create_user_model)

    return create_user_model

@router.post("/token", response_model=Token)
async def login_for_access_token(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: db_dependency):
    # OAuth2PasswordRequestForm contains grant_type, username (require), password (require), scope, client_id, client_secret info variables
    # return form_data.username
    user = authenticate_user(form_data.username, form_data.password, db)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")
    token = create_access_token(user.username, user.id, user.role, timedelta(minutes=20))
    print(token)
    # - In the header of every API endpoint we're going to be passing in this bearer token, which is a JWT,
    return {'access_token': token, 'token_type': 'bearer'}

@router.get("/login-page")
def render_login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@router.get("/register-page")
def render_register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

