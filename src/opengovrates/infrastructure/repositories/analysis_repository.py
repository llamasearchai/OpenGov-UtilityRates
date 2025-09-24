"""Analysis repository implementation."""

import json
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ...domain.entities import Analysis
from ...domain.repositories import AnalysisRepository
from ..database.models import AnalysisModel


class SQLAlchemyAnalysisRepository(AnalysisRepository):
    """SQLAlchemy implementation of AnalysisRepository."""

    def __init__(self, session: AsyncSession):
        """Initialize repository with database session."""
        self.session = session

    async def save(self, analysis: Analysis) -> Analysis:
        """Save an analysis."""
        # Check if analysis already exists
        existing = await self.session.get(AnalysisModel, analysis.id)
        if existing:
            # Update existing
            existing.prompt = analysis.prompt
            existing.result = analysis.result
            existing.provider = analysis.provider
            existing.model = analysis.model
            existing.confidence_score = analysis.confidence_score
            existing.analysis_metadata = json.dumps(analysis.analysis_metadata, default=str)
            existing.rate_case_id = analysis.rate_case_id
            existing.cost_study_id = analysis.cost_study_id
            existing.updated_at = analysis.updated_at
            model = existing
        else:
            # Create new
            model = AnalysisModel(
                id=analysis.id,
                prompt=analysis.prompt,
                result=analysis.result,
                provider=analysis.provider,
                model=analysis.model,
                confidence_score=analysis.confidence_score,
                analysis_metadata=json.dumps(analysis.analysis_metadata, default=str),
                rate_case_id=analysis.rate_case_id,
                cost_study_id=analysis.cost_study_id,
                created_at=analysis.created_at,
                updated_at=analysis.updated_at,
            )
            self.session.add(model)

        await self.session.commit()
        await self.session.refresh(model)
        return self._model_to_entity(model)

    async def find_by_id(self, analysis_id: UUID) -> Optional[Analysis]:
        """Find an analysis by ID."""
        result = await self.session.execute(
            select(AnalysisModel).where(AnalysisModel.id == analysis_id)
        )
        model = result.scalar_one_or_none()
        return self._model_to_entity(model) if model else None

    async def find_by_rate_case(self, rate_case_id: UUID) -> List[Analysis]:
        """Find analyses by rate case ID."""
        result = await self.session.execute(
            select(AnalysisModel)
            .where(AnalysisModel.rate_case_id == rate_case_id)
            .order_by(AnalysisModel.created_at.desc())
        )
        models = result.scalars().all()
        return [self._model_to_entity(model) for model in models]

    async def find_by_cost_study(self, cost_study_id: UUID) -> List[Analysis]:
        """Find analyses by cost study ID."""
        result = await self.session.execute(
            select(AnalysisModel)
            .where(AnalysisModel.cost_study_id == cost_study_id)
            .order_by(AnalysisModel.created_at.desc())
        )
        models = result.scalars().all()
        return [self._model_to_entity(model) for model in models]

    async def find_by_provider(self, provider: str, skip: int = 0, limit: int = 100) -> List[Analysis]:
        """Find analyses by provider."""
        result = await self.session.execute(
            select(AnalysisModel)
            .where(AnalysisModel.provider == provider)
            .order_by(AnalysisModel.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        models = result.scalars().all()
        return [self._model_to_entity(model) for model in models]

    async def update(self, analysis: Analysis) -> Analysis:
        """Update an analysis."""
        return await self.save(analysis)

    async def delete(self, analysis_id: UUID) -> bool:
        """Delete an analysis."""
        result = await self.session.execute(
            select(AnalysisModel).where(AnalysisModel.id == analysis_id)
        )
        model = result.scalar_one_or_none()
        if model:
            await self.session.delete(model)
            await self.session.commit()
            return True
        return False

    async def count(self) -> int:
        """Count total analyses."""
        result = await self.session.execute(
            select(AnalysisModel).with_only_columns([AnalysisModel.id])
        )
        return len(result.all())

    def _model_to_entity(self, model: AnalysisModel) -> Analysis:
        """Convert SQLAlchemy model to domain entity."""
        return Analysis(
            id=model.id,
            prompt=model.prompt,
            result=model.result,
            provider=model.provider,
            model=model.model,
            confidence_score=model.confidence_score,
            analysis_metadata=json.loads(model.analysis_metadata) if model.analysis_metadata else {},
            rate_case_id=model.rate_case_id,
            cost_study_id=model.cost_study_id,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )