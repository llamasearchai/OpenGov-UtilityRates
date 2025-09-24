"""CostStudy application service."""

from typing import List, Optional
from uuid import UUID

from ..domain.entities import CostStudy
from ..domain.repositories import CostStudyRepository
from ..domain.services import CostStudyAnalysisService


class CostStudyService:
    """Application service for cost study operations."""

    def __init__(self, cost_study_repository: CostStudyRepository):
        """Initialize service with repository."""
        self.repository = cost_study_repository
        self.analysis_service = CostStudyAnalysisService()

    async def create_cost_study(self, cost_study: CostStudy) -> CostStudy:
        """Create a new cost study."""
        # Validate completeness
        validation = self.analysis_service.validate_study_completeness(cost_study)
        if not validation["is_complete"]:
            raise ValueError(f"Cost study is incomplete: {', '.join(validation['missing_components'])}")

        return await self.repository.save(cost_study)

    async def get_cost_study(self, cost_study_id: UUID) -> Optional[CostStudy]:
        """Get a cost study by ID."""
        return await self.repository.find_by_id(cost_study_id)

    async def list_cost_studies_by_rate_case(self, rate_case_id: UUID) -> List[CostStudy]:
        """List cost studies by rate case ID."""
        return await self.repository.find_by_rate_case(rate_case_id)

    async def list_cost_studies_by_author(self, author: str, skip: int = 0, limit: int = 100) -> List[CostStudy]:
        """List cost studies by author."""
        return await self.repository.find_by_author(author, skip=skip, limit=limit)

    async def list_cost_studies_by_review_status(self, status: str, skip: int = 0, limit: int = 100) -> List[CostStudy]:
        """List cost studies by review status."""
        return await self.repository.find_by_review_status(status, skip=skip, limit=limit)

    async def update_cost_study(self, cost_study: CostStudy) -> CostStudy:
        """Update an existing cost study."""
        cost_study.update_timestamp()
        return await self.repository.update(cost_study)

    async def delete_cost_study(self, cost_study_id: UUID) -> bool:
        """Delete a cost study."""
        return await self.repository.delete(cost_study_id)

    async def increment_version(self, cost_study_id: UUID) -> Optional[CostStudy]:
        """Increment the version of a cost study."""
        cost_study = await self.get_cost_study(cost_study_id)
        if not cost_study:
            return None

        cost_study.increment_version()
        return await self.repository.update(cost_study)

    async def mark_for_review(self, cost_study_id: UUID) -> Optional[CostStudy]:
        """Mark a cost study for review."""
        cost_study = await self.get_cost_study(cost_study_id)
        if not cost_study:
            return None

        cost_study.mark_for_review()
        return await self.repository.update(cost_study)

    async def approve_review(self, cost_study_id: UUID) -> Optional[CostStudy]:
        """Approve a cost study review."""
        cost_study = await self.get_cost_study(cost_study_id)
        if not cost_study:
            return None

        cost_study.approve_review()
        return await self.repository.update(cost_study)

    async def extract_key_findings(self, cost_study_id: UUID) -> Optional[List[str]]:
        """Extract key findings from a cost study."""
        cost_study = await self.get_cost_study(cost_study_id)
        if not cost_study:
            return None

        return self.analysis_service.extract_key_findings(cost_study.content)

    async def calculate_methodology_score(self, cost_study_id: UUID) -> Optional[float]:
        """Calculate methodology quality score for a cost study."""
        cost_study = await self.get_cost_study(cost_study_id)
        if not cost_study:
            return None

        return self.analysis_service.calculate_methodology_score(cost_study.methodology)

    async def validate_completeness(self, cost_study_id: UUID) -> Optional[dict]:
        """Validate the completeness of a cost study."""
        cost_study = await self.get_cost_study(cost_study_id)
        if not cost_study:
            return None

        return self.analysis_service.validate_study_completeness(cost_study)

    async def count_cost_studies(self) -> int:
        """Count total cost studies."""
        return await self.repository.count()