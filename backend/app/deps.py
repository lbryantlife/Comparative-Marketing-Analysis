"""Dependencies for FastAPI routes."""
from typing import Generator
from .database import SessionLocal


def get_db() -> Generator:
    """Database session dependency."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

