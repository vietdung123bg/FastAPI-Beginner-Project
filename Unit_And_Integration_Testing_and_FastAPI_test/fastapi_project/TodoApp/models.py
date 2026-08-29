from .database import Base
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey

class Todos(Base):
    __tablename__ = "todos"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    description = Column(String)
    priority = Column(Integer)
    # 0 = False, 1 = True in a Database
    completed = Column(Boolean, default=False)
    owner_id = Column(Integer, ForeignKey("users.id"))

class Users(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String)
    username = Column(String)
    first_name = Column(String)
    last_name = Column(String)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
    role = Column(String)
    phone_number = Column(String)