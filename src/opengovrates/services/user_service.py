"""User service for user management operations."""

from typing import List, Optional
from uuid import UUID

from ..domain.entities import User
from ..domain.value_objects import UserRole
from opengovrates.infrastructure.repositories import SQLAlchemyUserRepository as UserRepository
from ..utils.logging import get_logger

logger = get_logger(__name__)


class UserService:
    """Service for user-related business operations."""

    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    async def get_user_by_id(self, user_id: UUID) -> Optional[User]:
        """Get user by ID."""
        return await self.user_repository.get_by_id(user_id)

    async def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        return await self.user_repository.find_by_email(email)

    async def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username."""
        return await self.user_repository.find_by_username(username)

    async def list_users(
        self,
        page: int = 1,
        size: int = 10,
        active_only: bool = True
    ) -> tuple[List[User], int]:
        """List users with pagination."""
        return await self.user_repository.list_users(
            page=page,
            size=size,
            active_only=active_only
        )

    async def create_user(self, user: User) -> User:
        """Create a new user."""
        # Additional business logic can be added here
        created_user = await self.user_repository.create(user)
        logger.info(f"User created: {created_user.id}")
        return created_user

    async def update_user(self, user_id: UUID, update_data: dict) -> User:
        """Update user information."""
        # Additional business logic can be added here
        updated_user = await self.user_repository.update(user_id, update_data)
        logger.info(f"User updated: {user_id}")
        return updated_user

    async def delete_user(self, user_id: UUID) -> None:
        """Delete a user."""
        await self.user_repository.delete(user_id)
        logger.info(f"User deleted: {user_id}")

    async def activate_user(self, user_id: UUID) -> User:
        """Activate a user account."""
        return await self.user_repository.update(user_id, {"is_active": True})

    async def deactivate_user(self, user_id: UUID) -> User:
        """Deactivate a user account."""
        return await self.user_repository.update(user_id, {"is_active": False})

    async def change_user_role(self, user_id: UUID, new_role: UserRole) -> User:
        """Change user role."""
        return await self.user_repository.update(user_id, {"role": new_role})

    async def update_last_login(self, user_id: UUID) -> None:
        """Update user's last login timestamp."""
        await self.user_repository.update_last_login(user_id)