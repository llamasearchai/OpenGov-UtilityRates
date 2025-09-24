"""User repository implementation."""

from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ...domain.entities import User
from ...domain.repositories import UserRepository
from ..database.models import UserModel


class SQLAlchemyUserRepository(UserRepository):
    """SQLAlchemy implementation of UserRepository."""

    def __init__(self, session: AsyncSession):
        """Initialize repository with database session."""
        self.session = session

    async def save(self, user: User) -> User:
        """Save a user."""
        # Check if user already exists
        existing = await self.session.get(UserModel, user.id)
        if existing:
            # Update existing
            existing.email = user.email
            existing.username = user.username
            existing.full_name = user.full_name
            existing.hashed_password = user.hashed_password
            existing.is_active = user.is_active
            existing.is_superuser = user.is_superuser
            existing.role = user.role
            existing.last_login = user.last_login
            existing.updated_at = user.updated_at
            model = existing
        else:
            # Create new
            model = UserModel(
                id=user.id,
                email=user.email,
                username=user.username,
                full_name=user.full_name,
                hashed_password=user.hashed_password,
                is_active=user.is_active,
                is_superuser=user.is_superuser,
                role=user.role,
                last_login=user.last_login,
                created_at=user.created_at,
                updated_at=user.updated_at,
            )
            self.session.add(model)

        await self.session.commit()
        await self.session.refresh(model)
        return self._model_to_entity(model)

    async def find_by_id(self, user_id: UUID) -> Optional[User]:
        """Find a user by ID."""
        result = await self.session.execute(
            select(UserModel).where(UserModel.id == user_id)
        )
        model = result.scalar_one_or_none()
        return self._model_to_entity(model) if model else None

    async def find_by_email(self, email: str) -> Optional[User]:
        """Find a user by email."""
        result = await self.session.execute(
            select(UserModel).where(UserModel.email == email)
        )
        model = result.scalar_one_or_none()
        return self._model_to_entity(model) if model else None

    async def find_by_username(self, username: str) -> Optional[User]:
        """Find a user by username."""
        result = await self.session.execute(
            select(UserModel).where(UserModel.username == username)
        )
        model = result.scalar_one_or_none()
        return self._model_to_entity(model) if model else None

    async def find_all(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Find all users with pagination."""
        result = await self.session.execute(
            select(UserModel)
            .order_by(UserModel.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        models = result.scalars().all()
        return [self._model_to_entity(model) for model in models]

    async def find_active_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Find active users."""
        result = await self.session.execute(
            select(UserModel)
            .where(UserModel.is_active == True)
            .order_by(UserModel.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        models = result.scalars().all()
        return [self._model_to_entity(model) for model in models]

    async def update(self, user: User) -> User:
        """Update a user."""
        return await self.save(user)

    async def update_last_login(self, user_id: UUID) -> None:
        """Update user's last login timestamp."""
        from datetime import datetime
        result = await self.session.execute(
            select(UserModel).where(UserModel.id == user_id)
        )
        model = result.scalar_one_or_none()
        if model:
            model.last_login = datetime.utcnow()
            await self.session.commit()

    async def update_password(self, user_id: UUID, hashed_password: str) -> None:
        """Update user's password."""
        result = await self.session.execute(
            select(UserModel).where(UserModel.id == user_id)
        )
        model = result.scalar_one_or_none()
        if model:
            model.hashed_password = hashed_password
            await self.session.commit()

    async def get_by_id(self, user_id: UUID) -> Optional[User]:
        """Get user by ID (alias for find_by_id)."""
        return await self.find_by_id(user_id)

    async def delete(self, user_id: UUID) -> bool:
        """Delete a user."""
        result = await self.session.execute(
            select(UserModel).where(UserModel.id == user_id)
        )
        model = result.scalar_one_or_none()
        if model:
            await self.session.delete(model)
            await self.session.commit()
            return True
        return False

    async def count(self) -> int:
        """Count total users."""
        result = await self.session.execute(
            select(UserModel).with_only_columns([UserModel.id])
        )
        return len(result.all())

    def _model_to_entity(self, model: UserModel) -> User:
        """Convert SQLAlchemy model to domain entity."""
        return User(
            id=model.id,
            email=model.email,
            username=model.username,
            full_name=model.full_name,
            hashed_password=model.hashed_password,
            is_active=model.is_active,
            is_superuser=model.is_superuser,
            role=model.role,
            last_login=model.last_login,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )