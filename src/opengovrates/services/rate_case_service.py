"""Rate case service for business operations."""

from typing import List, Optional
from uuid import UUID

from ..domain.entities import RateCase
from opengovrates.infrastructure.repositories import SQLAlchemyRateCaseRepository as RateCaseRepository
from ..utils.logging import get_logger

logger = get_logger(__name__)


class RateCaseService:
    """Service for rate case business operations."""

    def __init__(self, rate_case_repository: RateCaseRepository):
        self.rate_case_repository = rate_case_repository

    async def get_rate_case_by_id(self, rate_case_id: UUID) -> Optional[RateCase]:
        """Get rate case by ID."""
        return await self.rate_case_repository.find_by_id(rate_case_id)

    async def list_rate_cases(
        self,
        page: int = 1,
        size: int = 10,
        filters: Optional[dict] = None,
    ) -> tuple[List[RateCase], int]:
        """List rate cases with pagination and filtering."""
        return await self.rate_case_repository.list_rate_cases(
            page=page,
            size=size,
            filters=filters or {},
        )

    async def create_rate_case(self, rate_case: RateCase) -> RateCase:
        """Create a new rate case."""
        created_rate_case = await self.rate_case_repository.save(rate_case)
        logger.info(f"Rate case created: {created_rate_case.id}")
        return created_rate_case

    async def update_rate_case(self, rate_case_id: UUID, update_data: dict) -> RateCase:
        """Update a rate case."""
        # Get existing rate case
        existing = await self.rate_case_repository.find_by_id(rate_case_id)
        if not existing:
            raise ValueError(f"Rate case {rate_case_id} not found")

        # Apply updates
        for key, value in update_data.items():
            if hasattr(existing, key):
                setattr(existing, key, value)

        existing.update_timestamp()

        updated_rate_case = await self.rate_case_repository.save(existing)
        logger.info(f"Rate case updated: {rate_case_id}")
        return updated_rate_case

    async def delete_rate_case(self, rate_case_id: UUID) -> None:
        """Delete a rate case."""
        deleted = await self.rate_case_repository.delete(rate_case_id)
        if deleted:
            logger.info(f"Rate case deleted: {rate_case_id}")
        else:
            raise ValueError(f"Rate case {rate_case_id} not found")

    async def search_rate_cases(
        self,
        query: str,
        page: int = 1,
        size: int = 10,
    ) -> tuple[List[RateCase], int]:
        """Search rate cases by query."""
        return await self.rate_case_repository.search_rate_cases(
            query=query,
            page=page,
            size=size,
        )

    async def get_rate_cases_by_utility(
        self,
        utility_name: str,
        page: int = 1,
        size: int = 10,
    ) -> tuple[List[RateCase], int]:
        """Get rate cases by utility name."""
        return await self.rate_case_repository.find_by_utility(
            utility_name=utility_name,
            page=page,
            size=size,
        )

    async def get_rate_cases_by_status(
        self,
        status: str,
        page: int = 1,
        size: int = 10,
    ) -> tuple[List[RateCase], int]:
        """Get rate cases by status."""
        return await self.rate_case_repository.find_by_status(
            status=status,
            page=page,
            size=size,
        )