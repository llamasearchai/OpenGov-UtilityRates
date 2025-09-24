"""Rate cases API routes."""

from typing import Any, List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from opengovrates.api.dependencies import (
    get_analysis_repository,
    get_cost_study_repository,
    get_current_active_user,
    get_current_superuser,
    get_db,
    get_rate_case_repository,
    log_request,
)
from opengovrates.api.schemas import (
    AnalysisListResponse,
    AnalysisResponse,
    CostStudyListResponse,
    CostStudyResponse,
    PaginationParams,
    RateCaseCreate,
    RateCaseListResponse,
    RateCaseResponse,
    RateCaseUpdate,
    SearchFilters,
)
from opengovrates.infrastructure.repositories import (
    SQLAlchemyAnalysisRepository as AnalysisRepository,
    SQLAlchemyCostStudyRepository as CostStudyRepository,
    SQLAlchemyRateCaseRepository as RateCaseRepository,
)
from opengovrates.services.rate_case_service import RateCaseService
from opengovrates.utils.logging import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.get("/", response_model=RateCaseListResponse)
async def list_rate_cases(
    pagination: PaginationParams = Depends(),
    filters: SearchFilters = Depends(),
    current_user: dict = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> Any:
    """List rate cases with pagination and filtering."""
    try:
        rate_case_repo = RateCaseRepository(db)
        service = RateCaseService(rate_case_repo)

        filter_dict = filters.dict(exclude_unset=True)
        rate_cases, total = await service.list_rate_cases(
            page=pagination.page,
            size=pagination.size,
            filters=filter_dict,
        )

        return RateCaseListResponse(
            items=[RateCaseResponse.from_orm(rc) for rc in rate_cases],
            total=total,
            page=pagination.page,
            size=pagination.size,
            pages=(total + pagination.size - 1) // pagination.size,
        )

    except Exception as e:
        logger.error(f"List rate cases error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list rate cases",
        )


@router.post("/", response_model=RateCaseResponse, status_code=status.HTTP_201_CREATED)
async def create_rate_case(
    rate_case_data: RateCaseCreate,
    current_user: dict = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> Any:
    """Create a new rate case."""
    try:
        # Use absolute imports for domain entities/value objects
        from opengovrates.domain.entities import RateCase
        from opengovrates.domain.value_objects import CasePriority, CaseStatus

        rate_case = RateCase(
            name=rate_case_data.name,
            description=rate_case_data.description,
            case_number=rate_case_data.case_number,
            utility_name=rate_case_data.utility_name,
            filing_date=rate_case_data.filing_date,
            status=rate_case_data.status,
            priority=rate_case_data.priority,
            state=rate_case_data.state,
        )

        rate_case_repo = RateCaseRepository(db)
        service = RateCaseService(rate_case_repo)

        created_rate_case = await service.create_rate_case(rate_case)

        logger.info(f"Rate case created: {created_rate_case.id} by user: {current_user['username']}")
        return RateCaseResponse.from_orm(created_rate_case)

    except Exception as e:
        logger.error(f"Create rate case error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create rate case",
        )


@router.get("/{rate_case_id}", response_model=RateCaseResponse)
async def get_rate_case(
    rate_case_id: UUID,
    current_user: dict = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> Any:
    """Get a specific rate case by ID."""
    try:
        rate_case_repo = RateCaseRepository(db)
        service = RateCaseService(rate_case_repo)

        rate_case = await service.get_rate_case_by_id(rate_case_id)
        if not rate_case:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Rate case not found",
            )

        return RateCaseResponse.from_orm(rate_case)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get rate case error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get rate case",
        )


@router.put("/{rate_case_id}", response_model=RateCaseResponse)
async def update_rate_case(
    rate_case_id: UUID,
    rate_case_data: RateCaseUpdate,
    current_user: dict = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> Any:
    """Update a rate case."""
    try:
        rate_case_repo = RateCaseRepository(db)
        service = RateCaseService(rate_case_repo)

        # Check if rate case exists
        existing_rate_case = await service.get_rate_case_by_id(rate_case_id)
        if not existing_rate_case:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Rate case not found",
            )

        # Update fields
        update_data = rate_case_data.dict(exclude_unset=True)
        updated_rate_case = await service.update_rate_case(rate_case_id, update_data)

        logger.info(f"Rate case updated: {rate_case_id} by user: {current_user['username']}")
        return RateCaseResponse.from_orm(updated_rate_case)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Update rate case error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update rate case",
        )


@router.delete("/{rate_case_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_rate_case(
    rate_case_id: UUID,
    current_user: dict = Depends(get_current_superuser),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> None:
    """Delete a rate case (superuser only)."""
    try:
        rate_case_repo = RateCaseRepository(db)
        service = RateCaseService(rate_case_repo)

        # Check if rate case exists
        existing_rate_case = await service.get_rate_case_by_id(rate_case_id)
        if not existing_rate_case:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Rate case not found",
            )

        await service.delete_rate_case(rate_case_id)

        logger.info(f"Rate case deleted: {rate_case_id} by user: {current_user['username']}")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete rate case error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete rate case",
        )


@router.get("/{rate_case_id}/cost-studies", response_model=CostStudyListResponse)
async def get_rate_case_cost_studies(
    rate_case_id: UUID,
    pagination: PaginationParams = Depends(),
    current_user: dict = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> Any:
    """Get cost studies for a specific rate case."""
    try:
        # Check if rate case exists
        rate_case_repo = RateCaseRepository(db)
        service = RateCaseService(rate_case_repo)

        rate_case = await service.get_rate_case_by_id(rate_case_id)
        if not rate_case:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Rate case not found",
            )

        cost_study_repo = CostStudyRepository(db)
        cost_studies, total = await cost_study_repo.list_by_rate_case(
            rate_case_id=rate_case_id,
            page=pagination.page,
            size=pagination.size,
        )

        return CostStudyListResponse(
            items=[CostStudyResponse.from_orm(cs) for cs in cost_studies],
            total=total,
            page=pagination.page,
            size=pagination.size,
            pages=(total + pagination.size - 1) // pagination.size,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get rate case cost studies error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get cost studies",
        )


@router.get("/{rate_case_id}/analyses", response_model=AnalysisListResponse)
async def get_rate_case_analyses(
    rate_case_id: UUID,
    pagination: PaginationParams = Depends(),
    current_user: dict = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> Any:
    """Get analyses for a specific rate case."""
    try:
        # Check if rate case exists
        rate_case_repo = RateCaseRepository(db)
        service = RateCaseService(rate_case_repo)

        rate_case = await service.get_rate_case_by_id(rate_case_id)
        if not rate_case:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Rate case not found",
            )

        analysis_repo = AnalysisRepository(db)
        analyses, total = await analysis_repo.list_by_rate_case(
            rate_case_id=rate_case_id,
            page=pagination.page,
            size=pagination.size,
        )

        return AnalysisListResponse(
            items=[AnalysisResponse.from_orm(a) for a in analyses],
            total=total,
            page=pagination.page,
            size=pagination.size,
            pages=(total + pagination.size - 1) // pagination.size,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get rate case analyses error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get analyses",
        )