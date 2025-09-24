"""Database session and connection management."""

import json
from typing import AsyncGenerator, Optional

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import sessionmaker

from ...core.config import get_settings


class DatabaseSessionManager:
    """Manages database sessions and connections."""

    def __init__(self, database_url: Optional[str] = None):
        """Initialize the database session manager."""
        self.settings = get_settings()
        self.database_url = database_url or self.settings.database_url

        # Convert SQLite URL to async format if needed
        if self.database_url.startswith("sqlite:///"):
            self.database_url = f"sqlite+aiosqlite://{self.database_url[10:]}"

        # Create async engine
        self.engine = create_async_engine(
            self.database_url,
            echo=self.settings.debug,
            pool_pre_ping=True,
            pool_recycle=300,
            connect_args={"check_same_thread": False} if "sqlite" in self.database_url else {},
        )

        # Create session factory
        self.async_session_factory = async_sessionmaker(
            bind=self.engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )

    async def create_tables(self) -> None:
        """Create all database tables."""
        from .models import Base
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def drop_tables(self) -> None:
        """Drop all database tables."""
        from .models import Base
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)

    def get_session_factory(self) -> async_sessionmaker[AsyncSession]:
        """Get the async session factory."""
        return self.async_session_factory

    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """Get a database session."""
        async with self.async_session_factory() as session:
            try:
                yield session
            finally:
                await session.close()


# Global session manager instance
_session_manager: Optional[DatabaseSessionManager] = None


def get_session_manager() -> DatabaseSessionManager:
    """Get the global database session manager."""
    global _session_manager
    if _session_manager is None:
        _session_manager = DatabaseSessionManager()
    return _session_manager


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for getting database sessions in FastAPI."""
    session_manager = get_session_manager()
    async with session_manager.get_session() as session:
        try:
            yield session
        finally:
            await session.close()


# Utility functions for JSON serialization
def serialize_json(data: dict) -> str:
    """Serialize dictionary to JSON string."""
    return json.dumps(data, default=str, sort_keys=True)


def deserialize_json(data: str) -> dict:
    """Deserialize JSON string to dictionary."""
    return json.loads(data) if data else {}