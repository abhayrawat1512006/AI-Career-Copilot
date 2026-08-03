import os
import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.db.models import Base

logger = logging.getLogger(__name__)

# Fallback to local SQLite database file if PostgreSQL environment is not set up
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./career_copilot.db")

# Fix postgresql protocol if provided as postgres://
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

connect_args = {"check_same_thread": False} if "sqlite" in DATABASE_URL else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """Initializes schema tables in database."""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database schema initialized successfully.")
    except Exception as e:
        logger.error(f"Error initializing DB: {e}")

def get_db():
    """Dependency session generator."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
