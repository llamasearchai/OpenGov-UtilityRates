"""Application services for business logic."""

from typing import List, Optional
from uuid import UUID

from ..domain.entities import RateCase
from ..domain.repositories import RateCaseRepository
from ..domain.services import RateCaseAnalysisService


class RateCaseService:
    """Application service for rate case operations."""

    def __init__(self, rate_case_repository: RateCaseRepository):
        """Initialize service with repository."""
        self.repository = rate_case_repository
        self.analysis_service = RateCaseAnalysisService()

    async def create_rate_case(self, rate_case: RateCase) -> RateCase:
        """Create a new rate case."""
        # Validate case number format if provided
        if rate_case.case_number and not self.analysis_service.validate_case_number_format(rate_case.case_number):
            raise ValueError(f"Invalid case number format: {rate_case.case_number}")

        return await self.repository.save(rate_case)

    async def get_rate_case(self, rate_case_id: UUID) -> Optional[RateCase]:
        """Get a rate case by ID."""
        return await self.repository.find_by_id(rate_case_id)

    async def list_rate_cases(self, skip: int = 0, limit: int = 100) -> List[RateCase]:
        """List all rate cases with pagination."""
        return await self.repository.find_all(skip=skip, limit=limit)

    async def list_rate_cases_by_status(self, status: str, skip: int = 0, limit: int = 100) -> List[RateCase]:
        """List rate cases by status."""
        return await self.repository.find_by_status(status, skip=skip, limit=limit)

    async def list_rate_cases_by_utility(self, utility_name: str, skip: int = 0, limit: int = 100) -> List[RateCase]:
        """List rate cases by utility name."""
        return await self.repository.find_by_utility(utility_name, skip=skip, limit=limit)

    async def update_rate_case(self, rate_case: RateCase) -> RateCase:
        """Update an existing rate case."""
        # Validate case number format if provided
        if rate_case.case_number and not self.analysis_service.validate_case_number_format(rate_case.case_number):
            raise ValueError(f"Invalid case number format: {rate_case.case_number}")

        rate_case.update_timestamp()
        return await self.repository.update(rate_case)

    async def delete_rate_case(self, rate_case_id: UUID) -> bool:
        """Delete a rate case."""
        return await self.repository.delete(rate_case_id)

    async def submit_rate_case(self, rate_case_id: UUID) -> Optional[RateCase]:
        """Submit a rate case for review."""
        rate_case = await self.get_rate_case(rate_case_id)
        if not rate_case:
            return None

        rate_case.mark_as_submitted()
        return await self.repository.update(rate_case)

    async def approve_rate_case(self, rate_case_id: UUID) -> Optional[RateCase]:
        """Approve a rate case."""
        rate_case = await self.get_rate_case(rate_case_id)
        if not rate_case:
            return None

        rate_case.mark_as_approved()
        return await self.repository.update(rate_case)

    async def reject_rate_case(self, rate_case_id: UUID) -> Optional[RateCase]:
        """Reject a rate case."""
        rate_case = await self.get_rate_case(rate_case_id)
        if not rate_case:
            return None

        rate_case.mark_as_rejected()
        return await self.repository.update(rate_case)

    async def get_rate_case_complexity(self, rate_case_id: UUID) -> Optional[str]:
        """Get the complexity level of a rate case."""
        rate_case = await self.get_rate_case(rate_case_id)
        if not rate_case:
            return None

        return self.analysis_service.calculate_case_complexity(rate_case)

    async def get_rate_case_summary(self, rate_case_id: UUID) -> Optional[str]:
        """Get a comprehensive summary of a rate case."""
        # This would need to be implemented with analysis data
        # For now, return basic info
        rate_case = await self.get_rate_case(rate_case_id)
        if not rate_case:
            return None

        return f"Rate Case: {rate_case.name} - Status: {rate_case.status} - Utility: {rate_case.utility_name}"

    async def count_rate_cases(self) -> int:
        """Count total rate cases."""
        return await self.repository.count()