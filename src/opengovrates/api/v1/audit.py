"""Audit API routes."""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from opengovrates.api.dependencies import (
    get_audit_log_repository,
    get_current_active_user,
    get_current_superuser,
    get_db,
    log_request,
)
from opengovrates.api.schemas import (
    AuditLogListResponse,
    PaginationParams,
)
from opengovrates.infrastructure.repositories import SQLAlchemyAuditLogRepository as AuditLogRepository
from opengovrates.services.audit_service import AuditService
from opengovrates.utils.logging import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.get("/", response_model=AuditLogListResponse)
async def list_audit_logs(
    pagination: PaginationParams = Depends(),
    user_id: str = None,
    action: str = None,
    resource_type: str = None,
    current_user: dict = Depends(get_current_superuser),
    db: AsyncSession = Depends(get_db),
    _: None = Depends(log_request),
) -> Any:
    """List audit logs (superuser only)."""
    try:
        audit_repo = AuditLogRepository(db)
        service = AuditService(audit_repo)

        from uuid import UUID
        user_uuid = UUID(user_id) if user_id else None

        audit_logs, total = await service.list_audit_logs(
            page=pagination.page,
            size=pagination.size,
            user_id=user_uuid,
            action=action,
            resource_type=resource_type,
        )

        return AuditLogListResponse(
            items=audit_logs,  # Already AuditLogResponse objects
            total=total,
            page=pagination.page,
            size=pagination.size,
            pages=(total + pagination.size - 1) // pagination.size,
        )

    except Exception as e:
        logger.error(f"List audit logs error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list audit logs",
        )