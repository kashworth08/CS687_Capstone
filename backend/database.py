import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Load environment variables from the .env file
load_dotenv(dotenv_path = Path(__file__).resolve().parent / ".env")

# Retrieve the Neon database connection string
DATABASE_URL = os.getenv("DATABASE_URL")

# Make sure the connection string exists
if not DATABASE_URL:
    raise ValueError("DATABASE_URL is missing from the .env file")

# Create the database engine
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping = True
)

# Create database sessions
SessionLocal = sessionmaker(
    autocommit = False, 
    autoflush = False, 
    bind = engine
)

# Base class for all database models
Base = declarative_base()

# Provide a database session to API endpoints
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()