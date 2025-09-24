"""Domain layer for OpenRates.

This package contains the core business logic and domain models.
"""

from .entities import Analysis, AuditLog, BaseEntity, CostStudy, RateCase, User
from .repositories import (
    AnalysisRepository,
    AuditLogRepository,
    CostStudyRepository,
    RateCaseRepository,
    UserRepository,
)
from .services import (
    AnalysisQualityService,
    CostStudyAnalysisService,
    RateCaseAnalysisService,
)
from .value_objects import (
    AnalysisModel,
    AnalysisProvider,
    AuditAction,
    CasePriority,
    CaseStatus,
    ConfidenceScore,
    EmailAddress,
    ReviewStatus,
    UserRole,
    Version,
)

__all__ = [
    # Entities
    "BaseEntity",
    "RateCase",
    "CostStudy",
    "Analysis",
    "User",
    "AuditLog",
    # Value Objects
    "CaseStatus",
    "CasePriority",
    "ReviewStatus",
    "UserRole",
    "EmailAddress",
    "AnalysisProvider",
    "AnalysisModel",
    "ConfidenceScore",
    "Version",
    "AuditAction",
    # Repositories
    "RateCaseRepository",
    "CostStudyRepository",
    "AnalysisRepository",
    "UserRepository",
    "AuditLogRepository",
    # Services
    "RateCaseAnalysisService",
    "CostStudyAnalysisService",
    "AnalysisQualityService",
]