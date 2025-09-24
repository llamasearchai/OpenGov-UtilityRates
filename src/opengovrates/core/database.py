"""Database management for OpenRates."""

import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional, AsyncGenerator

from sqlite_utils import Database
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from ..core.config import get_settings


class DatabaseManager:
    """Manages SQLite database operations for OpenRates."""

    def __init__(self, db_path: Optional[str] = None):
        """Initialize database manager."""
        settings = get_settings()
        self.db_path = db_path or settings.database_url.replace("sqlite:///", "")
        self.db = Database(self.db_path)

    def initialize(self, drop_existing: bool = False) -> None:
        """Initialize the database with schema."""
        if drop_existing and Path(self.db_path).exists():
            Path(self.db_path).unlink()

        # Create main table
        self.db["items"].create({
            "id": str,
            "name": str,
            "description": str,
            "created_at": str,
            "updated_at": str
        }, pk="id", if_not_exists=True)

        print(f"Database initialized at {self.db_path}")

    def seed_sample_data(self) -> None:
        """Seed database with sample data."""
        # Add sample data
        self.db["items"].insert([
            {"id": "1", "name": "Sample Item 1", "description": "First sample item"},
            {"id": "2", "name": "Sample Item 2", "description": "Second sample item"}
        ])

        print("Sample data seeded")

    def migrate(self) -> None:
        """Run database migrations."""
        # Add new columns if needed
        try:
            self.db["items"].add_column("status", str, default="active")
            print("Database migrations completed")
        except Exception as e:
            print(f"Migration note: {e}")


# SQLAlchemy async setup
from ..infrastructure.database.models import Base


# Global database engine and session factory
_engine = None
_async_session_maker = None


def init_db_engine() -> None:
    """Initialize the SQLAlchemy async engine."""
    global _engine, _async_session_maker

    settings = get_settings()

    # Convert SQLite URL to async format
    database_url = settings.database_url
    if database_url.startswith("sqlite:///"):
        database_url = f"sqlite+aiosqlite://{database_url[10:]}"

    _engine = create_async_engine(
        database_url,
        echo=settings.debug,
        future=True,
    )

    _async_session_maker = async_sessionmaker(
        _engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Get async database session."""
    if _async_session_maker is None:
        init_db_engine()

    async with _async_session_maker() as session:
        try:
            yield session
        finally:
            await session.close()


async def create_tables() -> None:
    """Create all database tables."""
    if _engine is None:
        init_db_engine()

    async with _engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)