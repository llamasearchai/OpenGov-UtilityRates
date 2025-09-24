"""Repository implementations for the infrastructure layer."""

import json
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession

from ...domain.entities import RateCase
from ...domain.repositories import RateCaseRepository
from ..database.models import RateCaseModel
from ..database.session import deserialize_json, serialize_json


class SQLAlchemyRateCaseRepository(RateCaseRepository):
    """SQLAlchemy implementation of RateCaseRepository."""

    def __init__(self, session: AsyncSession):
        """Initialize repository with database session."""
        self.session = session

    async def save(self, rate_case: RateCase) -> RateCase:
        """Save a rate case."""
        # Check if rate case already exists
        existing = await self.session.get(RateCaseModel, rate_case.id)
        if existing:
            # Update existing
            existing.name = rate_case.name
            existing.description = rate_case.description
            existing.case_number = rate_case.case_number
            existing.utility_name = rate_case.utility_name
            existing.filing_date = rate_case.filing_date
            existing.status = rate_case.status
            existing.priority = rate_case.priority
            existing.updated_at = rate_case.updated_at
            existing.state = str(rate_case.state)
            model = existing
        else:
            # Create new
            model = RateCaseModel(
                id=rate_case.id,
                name=rate_case.name,
                description=rate_case.description,
                case_number=rate_case.case_number,
                utility_name=rate_case.utility_name,
                filing_date=rate_case.filing_date,
                status=rate_case.status,
                priority=rate_case.priority,
                created_at=rate_case.created_at,
                updated_at=rate_case.updated_at,
                state=str(rate_case.state),
            )
            self.session.add(model)

        await self.session.commit()
        await self.session.refresh(model)
        return self._model_to_entity(model)

    async def find_by_id(self, rate_case_id: UUID) -> Optional[RateCase]:
        """Find a rate case by ID."""
        result = await self.session.execute(
            select(RateCaseModel).where(RateCaseModel.id == rate_case_id)
        )
        model = result.scalar_one_or_none()
        return self._model_to_entity(model) if model else None

    async def find_all(self, skip: int = 0, limit: int = 100) -> List[RateCase]:
        """Find all rate cases with pagination."""
        result = await self.session.execute(
            select(RateCaseModel)
            .order_by(RateCaseModel.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        models = result.scalars().all()
        return [self._model_to_entity(model) for model in models]

    async def find_by_status(self, status: str, skip: int = 0, limit: int = 100) -> List[RateCase]:
        """Find rate cases by status."""
        result = await self.session.execute(
            select(RateCaseModel)
            .where(RateCaseModel.status == status)
            .order_by(RateCaseModel.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        models = result.scalars().all()
        return [self._model_to_entity(model) for model in models]

    async def find_by_utility(self, utility_name: str, skip: int = 0, limit: int = 100) -> List[RateCase]:
        """Find rate cases by utility name."""
        result = await self.session.execute(
            select(RateCaseModel)
            .where(RateCaseModel.utility_name.ilike(f"%{utility_name}%"))
            .order_by(RateCaseModel.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        models = result.scalars().all()
        return [self._model_to_entity(model) for model in models]

    async def update(self, rate_case: RateCase) -> RateCase:
        """Update a rate case."""
        return await self.save(rate_case)

    async def delete(self, rate_case_id: UUID) -> bool:
        """Delete a rate case."""
        result = await self.session.execute(
            select(RateCaseModel).where(RateCaseModel.id == rate_case_id)
        )
        model = result.scalar_one_or_none()
        if model:
            await self.session.delete(model)
            await self.session.commit()
            return True
        return False

    async def count(self) -> int:
        """Count total rate cases."""
        result = await self.session.execute(
            select(RateCaseModel.id)
        )
        return len(result.all())

    async def list_rate_cases(self, page: int = 1, size: int = 10, filters: Optional[dict] = None) -> tuple[list[RateCase], int]:
        """List rate cases with pagination and optional simple filtering.

        Supported filters keys: status, priority, state, utility (partial match), query (search in name/description)
        """
        filters = filters or {}
        conditions = []
        if status := filters.get("status"):
            conditions.append(RateCaseModel.status == status)
        if priority := filters.get("priority"):
            conditions.append(RateCaseModel.priority == priority)
        if state := filters.get("state"):
            conditions.append(RateCaseModel.state == state)
        if utility := filters.get("utility"):
            conditions.append(RateCaseModel.utility_name.ilike(f"%{utility}%"))
        if query := filters.get("query"):
            q = f"%{query}%"
            conditions.append(or_(RateCaseModel.name.ilike(q), RateCaseModel.description.ilike(q)))

        base_stmt = select(RateCaseModel)
        if conditions:
            base_stmt = base_stmt.where(and_(*conditions))

        # Total count
        if conditions:
            total_stmt = select(RateCaseModel.id).where(and_(*conditions))
        else:
            total_stmt = select(RateCaseModel.id)
        total_result = await self.session.execute(total_stmt)
        total = len(total_result.all())

        # Paged results
        stmt = (
            base_stmt
            .order_by(RateCaseModel.created_at.desc())
            .offset((page - 1) * size)
            .limit(size)
        )
        result = await self.session.execute(stmt)
        models = result.scalars().all()
        return [self._model_to_entity(m) for m in models], total

    def _model_to_entity(self, model: RateCaseModel) -> RateCase:
        """Convert SQLAlchemy model to domain entity."""
        return RateCase(
            id=model.id,
            name=model.name,
            description=model.description,
            case_number=model.case_number,
            utility_name=model.utility_name,
            filing_date=model.filing_date,
            status=model.status,
            priority=model.priority,
            created_at=model.created_at,
            updated_at=model.updated_at,
            state=model.state,
        )