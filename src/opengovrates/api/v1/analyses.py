"""Analyses API routes."""

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from opengovrates.api.dependencies import (
    get_analysis_repository,
    get_current_active_user,
    get_current_superuser,
    get_db,
    log_request,
)
from opengovrates.api.schemas import (
    AnalysisCreate,
    AnalysisListResponse,
    AnalysisResponse,
    AnalysisUpdate,
    PaginationParams,
)
from opengovrates.infrastructure.repositories import SQLAlchemyAnalysisRepository as AnalysisRepository
from opengovrates.services.analysis_service import AnalysisService
from opengovrates.utils.logging import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.get("/", response_model=AnalysisListResponse)
async def list_analyses(
    pagination: PaginationParams = Depends(),
    rate_case_id: UUID = None,
    cost_study_id: UUID = None,
    current_user: dict = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> Any:
    """List analyses with pagination."""
    try:
        analysis_repo = AnalysisRepository(db)
        service = AnalysisService(analysis_repo)

        analyses, total = await service.list_analyses(
            page=pagination.page,
            size=pagination.size,
            rate_case_id=rate_case_id,
            cost_study_id=cost_study_id,
        )

        return AnalysisListResponse(
            items=[AnalysisResponse.from_orm(a) for a in analyses],
            total=total,
            page=pagination.page,
            size=pagination.size,
            pages=(total + pagination.size - 1) // pagination.size,
        )

    except Exception as e:
        logger.error(f"List analyses error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list analyses",
        )


@router.post("/", response_model=AnalysisResponse, status_code=status.HTTP_201_CREATED)
async def create_analysis(
    analysis_data: AnalysisCreate,
    current_user: dict = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> Any:
    """Create a new analysis."""
    try:
        # Use absolute import for domain entity to satisfy Pylance
        from opengovrates.domain.entities import Analysis

        analysis = Analysis(
            prompt=analysis_data.prompt,
            result="",  # Will be filled by AI service
            provider=analysis_data.provider,
            model=analysis_data.model or "gpt-3.5-turbo",
            confidence_score=None,
            metadata={},
            rate_case_id=analysis_data.rate_case_id,
            cost_study_id=analysis_data.cost_study_id,
        )

        analysis_repo = AnalysisRepository(db)
        service = AnalysisService(analysis_repo)

        created_analysis = await service.create_analysis(analysis)

        logger.info(f"Analysis created: {created_analysis.id} by user: {current_user['username']}")
        return AnalysisResponse.from_orm(created_analysis)

    except Exception as e:
        logger.error(f"Create analysis error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create analysis",
        )


@router.get("/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis(
    analysis_id: UUID,
    current_user: dict = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> Any:
    """Get a specific analysis by ID."""
    try:
        analysis_repo = AnalysisRepository(db)
        service = AnalysisService(analysis_repo)

        analysis = await service.get_analysis_by_id(analysis_id)
        if not analysis:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Analysis not found",
            )

        return AnalysisResponse.from_orm(analysis)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get analysis error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get analysis",
        )


@router.put("/{analysis_id}", response_model=AnalysisResponse)
async def update_analysis(
    analysis_id: UUID,
    analysis_data: AnalysisUpdate,
    current_user: dict = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> Any:
    """Update an analysis."""
    try:
        analysis_repo = AnalysisRepository(db)
        service = AnalysisService(analysis_repo)

        # Check if analysis exists
        existing_analysis = await service.get_analysis_by_id(analysis_id)
        if not existing_analysis:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Analysis not found",
            )

        # Update fields
        update_data = analysis_data.dict(exclude_unset=True)
        updated_analysis = await service.update_analysis(analysis_id, update_data)

        logger.info(f"Analysis updated: {analysis_id} by user: {current_user['username']}")
        return AnalysisResponse.from_orm(updated_analysis)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Update analysis error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update analysis",
        )


@router.delete("/{analysis_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_analysis(
    analysis_id: UUID,
    current_user: dict = Depends(get_current_superuser),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> None:
    """Delete an analysis (superuser only)."""
    try:
        analysis_repo = AnalysisRepository(db)
        service = AnalysisService(analysis_repo)

        # Check if analysis exists
        existing_analysis = await service.get_analysis_by_id(analysis_id)
        if not existing_analysis:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Analysis not found",
            )

        await service.delete_analysis(analysis_id)

        logger.info(f"Analysis deleted: {analysis_id} by user: {current_user['username']}")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete analysis error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete analysis",
        )