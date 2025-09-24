"""Cost studies API routes."""

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from opengovrates.api.dependencies import (
    get_cost_study_repository,
    get_current_active_user,
    get_current_superuser,
    get_db,
    log_request,
)
from opengovrates.api.schemas import (
    CostStudyCreate,
    CostStudyListResponse,
    CostStudyResponse,
    CostStudyUpdate,
    PaginationParams,
)
from opengovrates.infrastructure.repositories import SQLAlchemyCostStudyRepository as CostStudyRepository
from opengovrates.services.cost_study_service import CostStudyService
from opengovrates.utils.logging import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.get("/", response_model=CostStudyListResponse)
async def list_cost_studies(
    pagination: PaginationParams = Depends(),
    rate_case_id: UUID = None,
    current_user: dict = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> Any:
    """List cost studies with pagination."""
    try:
        cost_study_repo = CostStudyRepository(db)
        service = CostStudyService(cost_study_repo)

        cost_studies, total = await service.list_cost_studies(
            page=pagination.page,
            size=pagination.size,
            rate_case_id=rate_case_id,
        )

        return CostStudyListResponse(
            items=[CostStudyResponse.from_orm(cs) for cs in cost_studies],
            total=total,
            page=pagination.page,
            size=pagination.size,
            pages=(total + pagination.size - 1) // pagination.size,
        )

    except Exception as e:
        logger.error(f"List cost studies error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list cost studies",
        )


@router.post("/", response_model=CostStudyResponse, status_code=status.HTTP_201_CREATED)
async def create_cost_study(
    cost_study_data: CostStudyCreate,
    current_user: dict = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> Any:
    """Create a new cost study."""
    try:
        # Use absolute imports for domain entities/value objects
        from opengovrates.domain.entities import CostStudy
        from opengovrates.domain.value_objects import ReviewStatus

        cost_study = CostStudy(
            title=cost_study_data.title,
            content=cost_study_data.content,
            methodology=cost_study_data.methodology,
            rate_case_id=cost_study_data.rate_case_id,
            author=cost_study_data.author,
            review_status=ReviewStatus.DRAFT,
        )

        cost_study_repo = CostStudyRepository(db)
        service = CostStudyService(cost_study_repo)

        created_cost_study = await service.create_cost_study(cost_study)

        logger.info(f"Cost study created: {created_cost_study.id} by user: {current_user['username']}")
        return CostStudyResponse.from_orm(created_cost_study)

    except Exception as e:
        logger.error(f"Create cost study error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create cost study",
        )


@router.get("/{cost_study_id}", response_model=CostStudyResponse)
async def get_cost_study(
    cost_study_id: UUID,
    current_user: dict = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> Any:
    """Get a specific cost study by ID."""
    try:
        cost_study_repo = CostStudyRepository(db)
        service = CostStudyService(cost_study_repo)

        cost_study = await service.get_cost_study_by_id(cost_study_id)
        if not cost_study:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Cost study not found",
            )

        return CostStudyResponse.from_orm(cost_study)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get cost study error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get cost study",
        )


@router.put("/{cost_study_id}", response_model=CostStudyResponse)
async def update_cost_study(
    cost_study_id: UUID,
    cost_study_data: CostStudyUpdate,
    current_user: dict = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> Any:
    """Update a cost study."""
    try:
        cost_study_repo = CostStudyRepository(db)
        service = CostStudyService(cost_study_repo)

        # Check if cost study exists
        existing_cost_study = await service.get_cost_study_by_id(cost_study_id)
        if not existing_cost_study:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Cost study not found",
            )

        # Update fields
        update_data = cost_study_data.dict(exclude_unset=True)
        updated_cost_study = await service.update_cost_study(cost_study_id, update_data)

        logger.info(f"Cost study updated: {cost_study_id} by user: {current_user['username']}")
        return CostStudyResponse.from_orm(updated_cost_study)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Update cost study error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update cost study",
        )


@router.delete("/{cost_study_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_cost_study(
    cost_study_id: UUID,
    current_user: dict = Depends(get_current_superuser),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> None:
    """Delete a cost study (superuser only)."""
    try:
        cost_study_repo = CostStudyRepository(db)
        service = CostStudyService(cost_study_repo)

        # Check if cost study exists
        existing_cost_study = await service.get_cost_study_by_id(cost_study_id)
        if not existing_cost_study:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Cost study not found",
            )

        await service.delete_cost_study(cost_study_id)

        logger.info(f"Cost study deleted: {cost_study_id} by user: {current_user['username']}")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete cost study error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete cost study",
        )