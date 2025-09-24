"""API dependencies for dependency injection."""

from typing import AsyncGenerator, Optional
from uuid import UUID

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from opengovrates.core.database import get_db_session
from opengovrates.domain.value_objects import UserRole
from opengovrates.infrastructure.repositories import (
    SQLAlchemyAnalysisRepository as AnalysisRepository,
    SQLAlchemyAuditLogRepository as AuditLogRepository,
    SQLAlchemyCostStudyRepository as CostStudyRepository,
    SQLAlchemyRateCaseRepository as RateCaseRepository,
    SQLAlchemyUserRepository as UserRepository,
)
from opengovrates.services.auth_service import AuthService
from opengovrates.utils.logging import get_logger

logger = get_logger(__name__)

# Security scheme
security = HTTPBearer(auto_error=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Get database session dependency."""
    async for session in get_db_session():
        yield session


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Get current authenticated user dependency."""
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication credentials not provided",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        # Decode and validate token
        auth_service = AuthService()
        payload = auth_service.decode_token(credentials.credentials)

        user_id = payload.get("user_id") or payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Get user from database
        user_repo = UserRepository(db)
        from uuid import UUID as _UUID
        try:
            user_uuid = _UUID(str(user_id))
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid user identifier in token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        user = await user_repo.get_by_id(user_uuid)

        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": user.role,
            "is_superuser": user.is_superuser,
        }

    except Exception as e:
        logger.error(f"Authentication error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_active_user(current_user: dict = Depends(get_current_user)) -> dict:
    """Get current active user dependency."""
    return current_user


async def get_current_superuser(current_user: dict = Depends(get_current_user)) -> dict:
    """Get current superuser dependency."""
    if not current_user.get("is_superuser"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Superuser privileges required",
        )
    return current_user


def require_role(required_role: UserRole):
    """Create a dependency that requires a specific role."""

    async def role_checker(current_user: dict = Depends(get_current_user)) -> dict:
        user_role = UserRole(current_user.get("role"))
        # Compare role hierarchy based on enum ordering list
        role_order = list(UserRole)
        if role_order.index(user_role) < role_order.index(required_role):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role {required_role.value} or higher required",
            )
        return current_user

    return role_checker


async def get_optional_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> Optional[dict]:
    """Get optional current user (for endpoints that work with or without auth)."""
    if not credentials:
        return None

    try:
        return await get_current_user(credentials, db)
    except HTTPException:
        return None


async def log_request(request: Request, current_user: Optional[dict] = Depends(get_optional_current_user)):
    """Log API request for auditing."""
    logger.info(
        f"API Request: {request.method} {request.url.path} - "
        f"User: {current_user.get('username') if current_user else 'Anonymous'} - "
        f"IP: {request.client.host if request.client else 'Unknown'}"
    )


# Service dependencies
def get_auth_service() -> AuthService:
    """Get authentication service dependency."""
    return AuthService()


# Repository dependencies
def get_user_repository(db: AsyncSession = Depends(get_db)) -> UserRepository:
    """Get user repository dependency."""
    return UserRepository(db)


from ..infrastructure.repositories import (
    SQLAlchemyAnalysisRepository as AnalysisRepository,
    SQLAlchemyAuditLogRepository as AuditLogRepository,
    SQLAlchemyCostStudyRepository as CostStudyRepository,
    SQLAlchemyRateCaseRepository as RateCaseRepository,
    SQLAlchemyUserRepository as UserRepository,
)


def get_rate_case_repository(db: AsyncSession = Depends(get_db)) -> RateCaseRepository:
    """Get rate case repository dependency."""
    return RateCaseRepository(db)


def get_cost_study_repository(db: AsyncSession = Depends(get_db)) -> CostStudyRepository:
    """Get cost study repository dependency."""
    return CostStudyRepository(db)


def get_analysis_repository(db: AsyncSession = Depends(get_db)) -> AnalysisRepository:
    """Get analysis repository dependency."""
    return AnalysisRepository(db)


def get_audit_log_repository(db: AsyncSession = Depends(get_db)) -> AuditLogRepository:
    """Get audit log repository dependency."""
    return AuditLogRepository(db)