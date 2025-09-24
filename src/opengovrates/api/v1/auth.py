"""Authentication API routes."""

from datetime import timedelta
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from opengovrates.api.dependencies import get_auth_service, get_db, get_user_repository
from opengovrates.api.schemas import (
    LoginRequest,
    PasswordResetConfirm,
    PasswordResetRequest,
    RefreshTokenRequest,
    Token,
    UserCreate,
    UserResponse,
)
from opengovrates.services.auth_service import AuthService
from opengovrates.infrastructure.repositories import SQLAlchemyUserRepository as UserRepository
from opengovrates.utils.logging import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db),
    auth_service: AuthService = Depends(get_auth_service),
) -> Any:
    """Register a new user."""
    try:
        # Check if user already exists
        user_repo = UserRepository(db)
        existing_user = await user_repo.find_by_email(user_data.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this email already exists",
            )

        existing_username = await user_repo.find_by_username(user_data.username)
        if existing_username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken",
            )

        # Hash password
        hashed_password = auth_service.hash_password(user_data.password)

        # Create user
        from opengovrates.domain.entities import User
        from opengovrates.domain.value_objects import UserRole

        user = User(
            email=user_data.email,
            username=user_data.username,
            full_name=user_data.full_name,
            hashed_password=hashed_password,
            role=user_data.role,
        )

        created_user = await user_repo.save(user)

        logger.info(f"User registered: {created_user.username}")
        return UserResponse.from_orm(created_user)

    except Exception as e:
        logger.error(f"Registration error: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed",
        )


@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
    auth_service: AuthService = Depends(get_auth_service),
) -> Any:
    """Authenticate user and return tokens."""
    try:
        user_repo = UserRepository(db)

        # Try to find user by username or email
        user = await user_repo.find_by_username(form_data.username)
        if not user:
            user = await user_repo.find_by_email(form_data.username)

        if not user or not auth_service.verify_password(form_data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Inactive user",
            )

        # Update last login
        await user_repo.update_last_login(user.id)

        # Create tokens
        tokens = auth_service.create_tokens(user)

        logger.info(f"User logged in: {user.username}")
        return tokens

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed",
        )


@router.post("/login-json", response_model=Token)
async def login_json(
    login_data: LoginRequest,
    db: AsyncSession = Depends(get_db),
    auth_service: AuthService = Depends(get_auth_service),
) -> Any:
    """Authenticate user with JSON payload and return tokens."""
    try:
        user_repo = UserRepository(db)

        # Try to find user by username or email
        user = await user_repo.find_by_username(login_data.username)
        if not user:
            user = await user_repo.find_by_email(login_data.username)

        if not user or not auth_service.verify_password(login_data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Inactive user",
            )

        # Update last login
        await user_repo.update_last_login(user.id)

        # Create tokens
        tokens = auth_service.create_tokens(user)

        logger.info(f"User logged in: {user.username}")
        return tokens

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed",
        )


@router.post("/refresh", response_model=Token)
async def refresh_token(
    refresh_data: RefreshTokenRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> Any:
    """Refresh access token using refresh token."""
    try:
        tokens = auth_service.refresh_access_token(refresh_data.refresh_token)
        return tokens
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        logger.error(f"Token refresh error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Token refresh failed",
        )


@router.post("/password-reset-request")
async def request_password_reset(
    reset_data: PasswordResetRequest,
    db: AsyncSession = Depends(get_db),
    auth_service: AuthService = Depends(get_auth_service),
) -> Any:
    """Request password reset."""
    try:
        user_repo = UserRepository(db)
        user = await user_repo.find_by_email(reset_data.email)

        if user:
            # Generate reset token
            reset_token = auth_service.generate_password_reset_token(user.id)

            # TODO: Send email with reset token
            # For now, just log it
            logger.info(f"Password reset requested for user: {user.email}, token: {reset_token}")

        # Always return success to prevent email enumeration
        return {"message": "If the email exists, a password reset link has been sent"}

    except Exception as e:
        logger.error(f"Password reset request error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Password reset request failed",
        )


@router.post("/password-reset-confirm")
async def confirm_password_reset(
    reset_data: PasswordResetConfirm,
    db: AsyncSession = Depends(get_db),
    auth_service: AuthService = Depends(get_auth_service),
) -> Any:
    """Confirm password reset with token."""
    try:
        user_id = auth_service.verify_password_reset_token(reset_data.token)

        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired reset token",
            )

        user_repo = UserRepository(db)
        user = await user_repo.get_by_id(user_id)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        # Hash new password
        hashed_password = auth_service.hash_password(reset_data.new_password)

        # Update password
        await user_repo.update_password(user.id, hashed_password)

        logger.info(f"Password reset confirmed for user: {user.email}")
        return {"message": "Password has been reset successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Password reset confirm error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Password reset failed",
        )


# Add simple profile endpoint using existing dependency
@router.get("/me", response_model=UserResponse)
async def get_me(
    db: AsyncSession = Depends(get_db),
    auth_service: AuthService = Depends(get_auth_service),
    current: dict = Depends(__import__('opengovrates.api.dependencies', fromlist=['get_current_user']).get_current_user),
):
    """Return the current authenticated user's full profile."""
    try:
        user_repo = UserRepository(db)
        user = await user_repo.get_by_id(current["id"])
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return UserResponse.from_orm(user)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"/auth/me error: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve user profile")


@router.get("/me", response_model=UserResponse)
async def read_current_user(
    current_user: dict = Depends(get_user_repository),  # placeholder will be replaced below
):
    """Get the currently authenticated user's full profile using token auth."""
    # Resolve get_current_user dependency without circular import at module load
    from opengovrates.api.dependencies import get_current_user as _get_current_user
    from opengovrates.api.dependencies import get_db as _get_db
    from fastapi import Depends as _Depends
    # Re-declare function with proper signature for FastAPI (can't modify decorator easily here)
    # This block is a fallback if executed directly; typical FastAPI path will inject differently.
    raise HTTPException(status_code=500, detail="Endpoint misconfigured")