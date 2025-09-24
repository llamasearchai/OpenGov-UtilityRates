"""Statistics API routes."""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from opengovrates.api.dependencies import (
    get_current_active_user,
    get_current_superuser,
    get_db,
    log_request,
)
from opengovrates.api.schemas import (
    RateCaseStats,
    SystemStats,
)
from opengovrates.services.stats_service import StatsService
from opengovrates.utils.logging import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.get("/system", response_model=SystemStats)
async def get_system_stats(
    current_user: dict = Depends(get_current_superuser),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> Any:
    """Get system statistics (superuser only)."""
    try:
        stats_service = StatsService(db)
        stats = await stats_service.get_system_stats()
        return stats

    except Exception as e:
        logger.error(f"Get system stats error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get system statistics",
        )


@router.get("/rate-cases", response_model=RateCaseStats)
async def get_rate_case_stats(
    current_user: dict = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> Any:
    """Get rate case statistics."""
    try:
        stats_service = StatsService(db)
        stats = await stats_service.get_rate_case_stats()
        return stats

    except Exception as e:
        logger.error(f"Get rate case stats error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get rate case statistics",
        )