"""Analysis service for business operations."""

from typing import List, Optional
from uuid import UUID

from ..domain.entities import Analysis
from opengovrates.infrastructure.repositories import SQLAlchemyAnalysisRepository as AnalysisRepository
from ..utils.logging import get_logger

logger = get_logger(__name__)


class AnalysisService:
    """Service for analysis business operations."""

    def __init__(self, analysis_repository: AnalysisRepository):
        self.analysis_repository = analysis_repository

    async def get_analysis_by_id(self, analysis_id: UUID) -> Optional[Analysis]:
        """Get analysis by ID."""
        return await self.analysis_repository.find_by_id(analysis_id)

    async def list_analyses(
        self,
        page: int = 1,
        size: int = 10,
        rate_case_id: Optional[UUID] = None,
        cost_study_id: Optional[UUID] = None,
    ) -> tuple[List[Analysis], int]:
        """List analyses with pagination."""
        return await self.analysis_repository.list_analyses(
            page=page,
            size=size,
            rate_case_id=rate_case_id,
            cost_study_id=cost_study_id,
        )

    async def create_analysis(self, analysis: Analysis) -> Analysis:
        """Create a new analysis."""
        created_analysis = await self.analysis_repository.save(analysis)
        logger.info(f"Analysis created: {created_analysis.id}")
        return created_analysis

    async def update_analysis(self, analysis_id: UUID, update_data: dict) -> Analysis:
        """Update an analysis."""
        # Get existing analysis
        existing = await self.analysis_repository.find_by_id(analysis_id)
        if not existing:
            raise ValueError(f"Analysis {analysis_id} not found")

        # Apply updates
        for key, value in update_data.items():
            if hasattr(existing, key):
                setattr(existing, key, value)

        existing.update_timestamp()

        updated_analysis = await self.analysis_repository.save(existing)
        logger.info(f"Analysis updated: {analysis_id}")
        return updated_analysis

    async def delete_analysis(self, analysis_id: UUID) -> None:
        """Delete an analysis."""
        deleted = await self.analysis_repository.delete(analysis_id)
        if deleted:
            logger.info(f"Analysis deleted: {analysis_id}")
        else:
            raise ValueError(f"Analysis {analysis_id} not found")

    async def get_analyses_by_rate_case(
        self,
        rate_case_id: UUID,
        page: int = 1,
        size: int = 10,
    ) -> tuple[List[Analysis], int]:
        """Get analyses for a specific rate case."""
        return await self.analysis_repository.find_by_rate_case(
            rate_case_id=rate_case_id,
            page=page,
            size=size,
        )

    async def get_analyses_by_cost_study(
        self,
        cost_study_id: UUID,
        page: int = 1,
        size: int = 10,
    ) -> tuple[List[Analysis], int]:
        """Get analyses for a specific cost study."""
        return await self.analysis_repository.find_by_cost_study(
            cost_study_id=cost_study_id,
            page=page,
            size=size,
        )

    async def get_analyses_by_provider(
        self,
        provider: str,
        page: int = 1,
        size: int = 10,
    ) -> tuple[List[Analysis], int]:
        """Get analyses by AI provider."""
        return await self.analysis_repository.find_by_provider(
            provider=provider,
            skip=(page - 1) * size,
            limit=size,
        )