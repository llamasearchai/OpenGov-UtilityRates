"""Cost study service for business operations."""

from typing import List, Optional
from uuid import UUID

from ..domain.entities import CostStudy
from opengovrates.infrastructure.repositories import SQLAlchemyCostStudyRepository as CostStudyRepository
from ..utils.logging import get_logger

logger = get_logger(__name__)


class CostStudyService:
    """Service for cost study business operations."""

    def __init__(self, cost_study_repository: CostStudyRepository):
        self.cost_study_repository = cost_study_repository

    async def get_cost_study_by_id(self, cost_study_id: UUID) -> Optional[CostStudy]:
        """Get cost study by ID."""
        return await self.cost_study_repository.find_by_id(cost_study_id)

    async def list_cost_studies(
        self,
        page: int = 1,
        size: int = 10,
        rate_case_id: Optional[UUID] = None,
    ) -> tuple[List[CostStudy], int]:
        """List cost studies with pagination."""
        return await self.cost_study_repository.list_cost_studies(
            page=page,
            size=size,
            rate_case_id=rate_case_id,
        )

    async def create_cost_study(self, cost_study: CostStudy) -> CostStudy:
        """Create a new cost study."""
        created_cost_study = await self.cost_study_repository.save(cost_study)
        logger.info(f"Cost study created: {created_cost_study.id}")
        return created_cost_study

    async def update_cost_study(self, cost_study_id: UUID, update_data: dict) -> CostStudy:
        """Update a cost study."""
        # Get existing cost study
        existing = await self.cost_study_repository.find_by_id(cost_study_id)
        if not existing:
            raise ValueError(f"Cost study {cost_study_id} not found")

        # Apply updates
        for key, value in update_data.items():
            if hasattr(existing, key):
                setattr(existing, key, value)

        existing.update_timestamp()

        updated_cost_study = await self.cost_study_repository.save(existing)
        logger.info(f"Cost study updated: {cost_study_id}")
        return updated_cost_study

    async def delete_cost_study(self, cost_study_id: UUID) -> None:
        """Delete a cost study."""
        deleted = await self.cost_study_repository.delete(cost_study_id)
        if deleted:
            logger.info(f"Cost study deleted: {cost_study_id}")
        else:
            raise ValueError(f"Cost study {cost_study_id} not found")

    async def get_cost_studies_by_rate_case(
        self,
        rate_case_id: UUID,
        page: int = 1,
        size: int = 10,
    ) -> tuple[List[CostStudy], int]:
        """Get cost studies for a specific rate case."""
        return await self.cost_study_repository.find_by_rate_case(
            rate_case_id=rate_case_id,
            page=page,
            size=size,
        )

    async def increment_version(self, cost_study_id: UUID) -> CostStudy:
        """Increment the version of a cost study."""
        cost_study = await self.cost_study_repository.find_by_id(cost_study_id)
        if not cost_study:
            raise ValueError(f"Cost study {cost_study_id} not found")

        cost_study.increment_version()
        updated = await self.cost_study_repository.save(cost_study)
        logger.info(f"Cost study version incremented: {cost_study_id} -> {updated.version}")
        return updated