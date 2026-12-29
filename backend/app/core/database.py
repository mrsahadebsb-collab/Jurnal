"""
Database configuration for FastAPI application using SQLAlchemy.
"""

from sqlalchemy import create_engine, MetaData
from sqlalchemy.orm import declarative_base, Session
from sqlalchemy.pool import StaticPool

from backend.app.core.config import settings


# Determine database type from settings
database_type = getattr(settings, 'DB_TYPE', 'postgresql').lower()

# Create engine
if database_type == "postgresql":
    engine = create_engine(
        settings.DATABASE_URL,
        pool_size=getattr(settings, 'POOL_SIZE', 10),
        max_overflow=getattr(settings, 'MAX_OVERFLOW', 20),
        echo=getattr(settings, 'ECHO_SQL', False),
    )
elif database_type == "sqlite":
    engine = create_engine(
        settings.DATABASE_URL,
        poolclass=StaticPool,
        forever=True,
        echo=getattr(settings, 'ECHO_SQL', False),
    )
else:
    raise ValueError(f"Unsupported database type: {database_type}")

# Create base class for models
Base = declarative_base()

# Create session local
SessionLocal = Session(bind=engine)


def get_db() -> Session:
    """Dependency to get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()