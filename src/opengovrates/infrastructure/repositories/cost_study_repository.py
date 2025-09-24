"""CostStudy repository implementation."""

from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ...domain.entities import CostStudy
from ...domain.repositories import CostStudyRepository
from ..database.models import CostStudyModel


class SQLAlchemyCostStudyRepository(CostStudyRepository):
    """SQLAlchemy implementation of CostStudyRepository."""

    def __init__(self, session: AsyncSession):
        """Initialize repository with database session."""
        self.session = session

    async def save(self, cost_study: CostStudy) -> CostStudy:
        """Save a cost study."""
        # Check if cost study already exists
        existing = await self.session.get(CostStudyModel, cost_study.id)
        if existing:
            # Update existing
            existing.title = cost_study.title
            existing.content = cost_study.content
            existing.methodology = cost_study.methodology
            existing.rate_case_id = cost_study.rate_case_id
            existing.author = cost_study.author
            existing.review_status = cost_study.review_status
            existing.version = cost_study.version
            existing.updated_at = cost_study.updated_at
            model = existing
        else:
            # Create new
            model = CostStudyModel(
                id=cost_study.id,
                title=cost_study.title,
                content=cost_study.content,
                methodology=cost_study.methodology,
                rate_case_id=cost_study.rate_case_id,
                author=cost_study.author,
                review_status=cost_study.review_status,
                version=cost_study.version,
                created_at=cost_study.created_at,
                updated_at=cost_study.updated_at,
            )
            self.session.add(model)

        await self.session.commit()
        await self.session.refresh(model)
        return self._model_to_entity(model)

    async def find_by_id(self, cost_study_id: UUID) -> Optional[CostStudy]:
        """Find a cost study by ID."""
        result = await self.session.execute(
            select(CostStudyModel).where(CostStudyModel.id == cost_study_id)
        )
        model = result.scalar_one_or_none()
        return self._model_to_entity(model) if model else None

    async def find_by_rate_case(self, rate_case_id: UUID) -> List[CostStudy]:
        """Find cost studies by rate case ID."""
        result = await self.session.execute(
            select(CostStudyModel)
            .where(CostStudyModel.rate_case_id == rate_case_id)
            .order_by(CostStudyModel.created_at.desc())
        )
        models = result.scalars().all()
        return [self._model_to_entity(model) for model in models]

    async def find_by_author(self, author: str, skip: int = 0, limit: int = 100) -> List[CostStudy]:
        """Find cost studies by author."""
        result = await self.session.execute(
            select(CostStudyModel)
            .where(CostStudyModel.author.ilike(f"%{author}%"))
            .order_by(CostStudyModel.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        models = result.scalars().all()
        return [self._model_to_entity(model) for model in models]

    async def find_by_review_status(self, status: str, skip: int = 0, limit: int = 100) -> List[CostStudy]:
        """Find cost studies by review status."""
        result = await self.session.execute(
            select(CostStudyModel)
            .where(CostStudyModel.review_status == status)
            .order_by(CostStudyModel.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        models = result.scalars().all()
        return [self._model_to_entity(model) for model in models]

    async def update(self, cost_study: CostStudy) -> CostStudy:
        """Update a cost study."""
        return await self.save(cost_study)

    async def delete(self, cost_study_id: UUID) -> bool:
        """Delete a cost study."""
        result = await self.session.execute(
            select(CostStudyModel).where(CostStudyModel.id == cost_study_id)
        )
        model = result.scalar_one_or_none()
        if model:
            await self.session.delete(model)
            await self.session.commit()
            return True
        return False

    async def count(self) -> int:
        """Count total cost studies."""
        result = await self.session.execute(
            select(CostStudyModel).with_only_columns([CostStudyModel.id])
        )
        return len(result.all())

    def _model_to_entity(self, model: CostStudyModel) -> CostStudy:
        """Convert SQLAlchemy model to domain entity."""
        return CostStudy(
            id=model.id,
            title=model.title,
            content=model.content,
            methodology=model.methodology,
            rate_case_id=model.rate_case_id,
            author=model.author,
            review_status=model.review_status,
            version=model.version,
            created_at=model.created_at,
        )