"""Users API routes."""

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from opengovrates.api.dependencies import (
    get_current_active_user,
    get_current_superuser,
    get_db,
    get_user_repository,
    log_request,
    require_role,
)
from opengovrates.domain.value_objects import UserRole
from opengovrates.api.schemas import (
    PaginationParams,
    UserListResponse,
    UserResponse,
    UserUpdate,
)
from opengovrates.infrastructure.repositories import SQLAlchemyUserRepository as UserRepository
from opengovrates.services.user_service import UserService
from opengovrates.utils.logging import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: dict = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> Any:
    """Get current user information."""
    try:
        user_repo = UserRepository(db)
        user = await user_repo.get_by_id(UUID(current_user["id"]))

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        return UserResponse.from_orm(user)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get current user error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get user information",
        )


@router.put("/me", response_model=UserResponse)
async def update_current_user(
    user_data: UserUpdate,
    current_user: dict = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> Any:
    """Update current user information."""
    try:
        user_repo = UserRepository(db)
        service = UserService(user_repo)

        # Users can only update their own info and cannot change role
        payload = user_data.dict(exclude_unset=True)
        if "role" in payload:
            payload.pop("role")

        updated_user = await service.update_user(UUID(current_user["id"]), payload)

        logger.info(f"User updated self: {current_user['username']}")
        return UserResponse.from_orm(updated_user)

    except Exception as e:
        logger.error(f"Update current user error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update user information",
        )


@router.get("/", response_model=UserListResponse)
async def list_users(
    pagination: PaginationParams = Depends(),
    current_user: dict = Depends(require_role(UserRole.ADMIN)),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> Any:
    """List users (admin only)."""
    try:
        user_repo = UserRepository(db)
        service = UserService(user_repo)

        users, total = await service.list_users(
            page=pagination.page,
            size=pagination.size,
        )

        return UserListResponse(
            items=[UserResponse.from_orm(u) for u in users],
            total=total,
            page=pagination.page,
            size=pagination.size,
            pages=(total + pagination.size - 1) // pagination.size,
        )

    except Exception as e:
        logger.error(f"List users error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list users",
        )


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: UUID,
    current_user: dict = Depends(require_role(UserRole.ADMIN)),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> Any:
    """Get a specific user by ID (admin only)."""
    try:
        user_repo = UserRepository(db)
        service = UserService(user_repo)

        user = await service.get_user_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        return UserResponse.from_orm(user)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get user error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get user",
        )


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: UUID,
    user_data: UserUpdate,
    current_user: dict = Depends(require_role(UserRole.ADMIN)),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> Any:
    """Update a user (admin only)."""
    try:
        user_repo = UserRepository(db)
        service = UserService(user_repo)

        # Check if user exists
        existing_user = await service.get_user_by_id(user_id)
        if not existing_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        # Update user
        updated_user = await service.update_user(user_id, user_data.dict(exclude_unset=True))

        logger.info(f"User updated: {user_id} by admin: {current_user['username']}")
        return UserResponse.from_orm(updated_user)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Update user error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update user",
        )


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: UUID,
    current_user: dict = Depends(get_current_superuser),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> None:
    """Delete a user (superuser only)."""
    try:
        user_repo = UserRepository(db)
        service = UserService(user_repo)

        # Check if user exists
        existing_user = await service.get_user_by_id(user_id)
        if not existing_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        # Prevent self-deletion
        if str(user_id) == current_user["id"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete your own account",
            )

        await service.delete_user(user_id)

        logger.info(f"User deleted: {user_id} by superuser: {current_user['username']}")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete user error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete user",
        )