"""
Database setup for MySQL/MariaDB using SQLAlchemy (sync)
Compatible with XAMPP MySQL
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from dotenv import load_dotenv
from pathlib import Path
import os

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Get database URL from environment
# Format: mysql+pymysql://user:password@host:port/database
DATABASE_URL = os.environ.get(
    'DATABASE_URL',
    'mysql+pymysql://root:@localhost:3306/rab_otomatis?charset=utf8mb4'
)

# Create engine
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,  # Verify connection before using
    pool_recycle=3600,   # Recycle connections every hour
    echo=False           # Set True to log SQL queries (debug)
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for ORM models
Base = declarative_base()


def get_db():
    """Dependency for FastAPI to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all tables if not exists"""
    # Import all models so they are registered with Base
    from db_models import (
        UserDB, MasterBahanDB, MasterUpahDB, MasterHSPDB,
        ProjectDB, VolumeCalculationDB, RABCalculationDB
    )
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully")
