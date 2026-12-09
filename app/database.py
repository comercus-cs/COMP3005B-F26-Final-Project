import os

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker
from models import Base

# Database configuration
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "fitness_club")

# Connect to the default PostgreSQL database
admin_url = URL.create(
    drivername="postgresql+psycopg2",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database="postgres"
)

admin_engine = create_engine(admin_url, isolation_level="AUTOCOMMIT")

def create_database():
    with admin_engine.connect() as connection:
        result = connection.execute(text("SELECT 1 FROM pg_database WHERE datname = :name"),
            {"name": DB_NAME}
        )
        if result.scalar() is None:
            connection.execute(text(f'CREATE DATABASE "{DB_NAME}"'))
            print(f"Database '{DB_NAME}' created.")
        else:
            print(f"Database '{DB_NAME}' already exists.")
    admin_engine.dispose()

# Create database if it doesn't exist
create_database()

# Connect to the application database
DATABASE_URL = URL.create(
    drivername="postgresql+psycopg2",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME
)

engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(
    bind=engine,
    expire_on_commit=False
)

def initialize_database():
    import models
    Base.metadata.create_all(engine)

def get_session():
    return SessionLocal()