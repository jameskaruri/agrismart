"""AgriSmart Database Module"""
import os
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import (
    create_engine, Column, String, Integer, DateTime, Boolean,
    Text, Numeric, JSON, ForeignKey, Index, event, func
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from importlib import import_module

Base = declarative_base()


def generate_uuid():
    """Generate UUID4 string"""
    return str(uuid.uuid4())


def get_datetime_now():
    """Get current UTC datetime"""
    return datetime.now(timezone.utc)


def _build_database_url(database_url: str = None) -> str:
    """Build database URL, ensuring psycopg2 driver is used for PostgreSQL"""
    if database_url is None:
        # Try to get from config
        try:
            from app.core.config import settings
            database_url = settings.DATABASE_URL
        except Exception:
            database_url = os.environ.get("DATABASE_URL")

    if not database_url:
        # Fall back to individual PostgreSQL settings
        from app.core.config import settings
        user = settings.POSTGRES_USER
        password = settings.POSTGRES_PASSWORD
        host = settings.POSTGRES_HOST
        port = settings.POSTGRES_PORT
        db = settings.POSTGRES_DB
        database_url = f"postgresql://{user}:{password}@{host}:{port}/{db}"

    # Only use psycopg2 for PostgreSQL URLs
    if database_url.startswith("postgresql://"):
        if "+psycopg" in database_url:
            return database_url.replace("+psycopg", "+psycopg2")
        if "+psycopg2" not in database_url:
            return database_url.replace("://", "+psycopg2://")
    # Leave SQLite and other URLs as-is
    return database_url


# Build the database URL and create engine
database_url = _build_database_url()

engine = create_engine(
    database_url,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
    echo=False,  # Set to True for SQL debugging
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)