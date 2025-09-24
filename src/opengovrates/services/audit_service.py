"""Audit service for logging and retrieving audit events."""

from typing import List, Optional
from uuid import UUID

from ..domain.entities import AuditLog
from opengovrates.infrastructure.repositories import SQLAlchemyAuditLogRepository as AuditLogRepository
from ..utils.logging import get_logger

logger = get_logger(__name__)


class AuditService:
    """Service for audit logging operations."""

    def __init__(self, audit_repository: AuditLogRepository):
        self.audit_repository = audit_repository

    async def log_event(
        self,
        user_id: Optional[UUID],
        action: str,
        resource_type: str,
        resource_id: Optional[UUID],
        details: dict = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> AuditLog:
        """Log an audit event."""
        audit_log = AuditLog(
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details or {},
            ip_address=ip_address,
            user_agent=user_agent,
        )

        created_log = await self.audit_repository.create(audit_log)
        logger.info(f"Audit log created: {created_log.id} - {action}")
        return created_log

    async def list_audit_logs(
        self,
        page: int = 1,
        size: int = 10,
        user_id: Optional[UUID] = None,
        action: Optional[str] = None,
        resource_type: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> tuple[List[AuditLog], int]:
        """List audit logs with filtering and pagination."""
        return await self.audit_repository.list_logs(
            page=page,
            size=size,
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            date_from=date_from,
            date_to=date_to,
        )

    async def get_audit_log_by_id(self, log_id: UUID) -> Optional[AuditLog]:
        """Get audit log by ID."""
        return await self.audit_repository.get_by_id(log_id)

    async def get_user_activity(
        self,
        user_id: UUID,
        page: int = 1,
        size: int = 10,
    ) -> tuple[List[AuditLog], int]:
        """Get activity logs for a specific user."""
        return await self.audit_repository.list_logs(
            page=page,
            size=size,
            user_id=user_id,
        )

    async def get_resource_activity(
        self,
        resource_type: str,
        resource_id: UUID,
        page: int = 1,
        size: int = 10,
    ) -> tuple[List[AuditLog], int]:
        """Get activity logs for a specific resource."""
        return await self.audit_repository.list_logs(
            page=page,
            size=size,
            resource_type=resource_type,
            resource_id=resource_id,
        )