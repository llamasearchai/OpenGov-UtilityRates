"""AuditLog repository implementation."""

import json
from datetime import datetime, timedelta
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ...domain.entities import AuditLog
from ...domain.repositories import AuditLogRepository
from ..database.models import AuditLogModel


class SQLAlchemyAuditLogRepository(AuditLogRepository):
    """SQLAlchemy implementation of AuditLogRepository."""

    def __init__(self, session: AsyncSession):
        """Initialize repository with database session."""
        self.session = session

    async def save(self, audit_log: AuditLog) -> AuditLog:
        """Save an audit log entry."""
        model = AuditLogModel(
            id=audit_log.id,
            user_id=audit_log.user_id,
            action=audit_log.action,
            resource_type=audit_log.resource_type,
            resource_id=audit_log.resource_id,
            details=json.dumps(audit_log.details, default=str),
            ip_address=audit_log.ip_address,
            user_agent=audit_log.user_agent,
            created_at=audit_log.created_at,
        )
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._model_to_entity(model)

    async def find_by_user(self, user_id: UUID, skip: int = 0, limit: int = 100) -> List[AuditLog]:
        """Find audit logs by user ID."""
        result = await self.session.execute(
            select(AuditLogModel)
            .where(AuditLogModel.user_id == user_id)
            .order_by(AuditLogModel.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        models = result.scalars().all()
        return [self._model_to_entity(model) for model in models]

    async def find_by_resource(self, resource_type: str, resource_id: UUID, skip: int = 0, limit: int = 100) -> List[AuditLog]:
        """Find audit logs by resource."""
        result = await self.session.execute(
            select(AuditLogModel)
            .where(
                (AuditLogModel.resource_type == resource_type) &
                (AuditLogModel.resource_id == resource_id)
            )
            .order_by(AuditLogModel.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        models = result.scalars().all()
        return [self._model_to_entity(model) for model in models]

    async def find_by_action(self, action: str, skip: int = 0, limit: int = 100) -> List[AuditLog]:
        """Find audit logs by action."""
        result = await self.session.execute(
            select(AuditLogModel)
            .where(AuditLogModel.action == action)
            .order_by(AuditLogModel.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        models = result.scalars().all()
        return [self._model_to_entity(model) for model in models]

    async def find_recent(self, hours: int = 24) -> List[AuditLog]:
        """Find recent audit logs within specified hours."""
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)
        result = await self.session.execute(
            select(AuditLogModel)
            .where(AuditLogModel.created_at >= cutoff_time)
            .order_by(AuditLogModel.created_at.desc())
        )
        models = result.scalars().all()
        return [self._model_to_entity(model) for model in models]

    async def count(self) -> int:
        """Count total audit log entries."""
        result = await self.session.execute(
            select(AuditLogModel).with_only_columns([AuditLogModel.id])
        )
        return len(result.all())

    def _model_to_entity(self, model: AuditLogModel) -> AuditLog:
        """Convert SQLAlchemy model to domain entity."""
        return AuditLog(
            id=model.id,
            user_id=model.user_id,
            action=model.action,
            resource_type=model.resource_type,
            resource_id=model.resource_id,
            details=json.loads(model.details) if model.details else {},
            ip_address=model.ip_address,
            user_agent=model.user_agent,
            created_at=model.created_at,
        )