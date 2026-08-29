from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# Connect to fastapi to sqlite
SQLALCHEMY_DATABASE_URL = 'sqlite:///./todosapp.db'

# Connect to fastapi to postgresql
# SQLALCHEMY_DATABASE_URL = 'postgresql://root:admin@localhost:5432/mydatabase'

# Connect to fastapi to mysql
# SQLALCHEMY_DATABASE_URL = 'mysql+pymysql://root:admin@127.0.0.1:3306/mysqldatabase'

# "check_same_thread": False => This is to prevent any kind of accident sharing of the same connection for different kind of requests.
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
# engine = create_engine(SQLALCHEMY_DATABASE_URL)

# - Now we need to create a session local and each instance of the session local will have a database session.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# - Now, we need to do is make sure that we can create a database object that we can then interact with later on.
# - So what we're saying here is later on, we want to be able to call our database.py file, be able to
# create a base which is an object of the database which will then be able to interact with the tables that we create in the future.
Base = declarative_base()