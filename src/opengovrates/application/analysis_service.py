"""Analysis application service."""

from typing import List, Optional
from uuid import UUID

from ..domain.entities import Analysis
from ..domain.repositories import AnalysisRepository
from ..domain.services import AnalysisQualityService
from ..domain.value_objects import AnalysisProvider


class AnalysisService:
    """Application service for analysis operations."""

    def __init__(self, analysis_repository: AnalysisRepository):
        """Initialize service with repository."""
        self.repository = analysis_repository
        self.quality_service = AnalysisQualityService()

    async def create_analysis(self, analysis: Analysis) -> Analysis:
        """Create a new analysis."""
        return await self.repository.save(analysis)

    async def get_analysis(self, analysis_id: UUID) -> Optional[Analysis]:
        """Get an analysis by ID."""
        return await self.repository.find_by_id(analysis_id)

    async def list_analyses_by_rate_case(self, rate_case_id: UUID) -> List[Analysis]:
        """List analyses by rate case ID."""
        return await self.repository.find_by_rate_case(rate_case_id)

    async def list_analyses_by_cost_study(self, cost_study_id: UUID) -> List[Analysis]:
        """List analyses by cost study ID."""
        return await self.repository.find_by_cost_study(cost_study_id)

    async def list_analyses_by_provider(self, provider: str, skip: int = 0, limit: int = 100) -> List[Analysis]:
        """List analyses by provider."""
        return await self.repository.find_by_provider(provider, skip=skip, limit=limit)

    async def update_analysis(self, analysis: Analysis) -> Analysis:
        """Update an existing analysis."""
        analysis.update_timestamp()
        return await self.repository.update(analysis)

    async def delete_analysis(self, analysis_id: UUID) -> bool:
        """Delete an analysis."""
        return await self.repository.delete(analysis_id)

    async def assess_analysis_quality(self, analysis_id: UUID) -> Optional[dict]:
        """Assess the quality of an analysis."""
        analysis = await self.get_analysis(analysis_id)
        if not analysis:
            return None

        return self.quality_service.assess_analysis_quality(analysis)

    async def compare_analyses(self, analysis_ids: List[UUID]) -> Optional[dict]:
        """Compare multiple analyses."""
        analyses = []
        for analysis_id in analysis_ids:
            analysis = await self.get_analysis(analysis_id)
            if analysis:
                analyses.append(analysis)

        if not analyses:
            return None

        return self.quality_service.compare_analyses(analyses)

    async def get_analyses_by_rate_case_with_quality(self, rate_case_id: UUID) -> List[dict]:
        """Get analyses by rate case with quality assessments."""
        analyses = await self.list_analyses_by_rate_case(rate_case_id)
        result = []

        for analysis in analyses:
            quality = self.quality_service.assess_analysis_quality(analysis)
            result.append({
                "analysis": analysis,
                "quality_assessment": quality
            })

        return result

    async def count_analyses(self) -> int:
        """Count total analyses."""
        return await self.repository.count()

    async def get_provider_statistics(self) -> dict:
        """Get statistics about analysis providers."""
        providers = ["openai", "ollama", "anthropic", "mock"]
        stats = {}

        for provider in providers:
            count = len(await self.list_analyses_by_provider(provider, limit=1000))
            stats[provider] = count

        return stats