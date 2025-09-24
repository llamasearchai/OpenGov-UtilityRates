"""Repository interfaces (ports) for the domain layer."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from ..domain.entities import Analysis, AuditLog, CostStudy, RateCase, User


class RateCaseRepository(ABC):
    """Repository interface for RateCase entities."""

    @abstractmethod
    async def save(self, rate_case: RateCase) -> RateCase:
        """Save a rate case."""
        pass

    @abstractmethod
    async def find_by_id(self, rate_case_id: UUID) -> Optional[RateCase]:
        """Find a rate case by ID."""
        pass

    @abstractmethod
    async def find_all(self, skip: int = 0, limit: int = 100) -> List[RateCase]:
        """Find all rate cases with pagination."""
        pass

    @abstractmethod
    async def find_by_status(self, status: str, skip: int = 0, limit: int = 100) -> List[RateCase]:
        """Find rate cases by status."""
        pass

    @abstractmethod
    async def find_by_utility(self, utility_name: str, skip: int = 0, limit: int = 100) -> List[RateCase]:
        """Find rate cases by utility name."""
        pass

    @abstractmethod
    async def update(self, rate_case: RateCase) -> RateCase:
        """Update a rate case."""
        pass

    @abstractmethod
    async def delete(self, rate_case_id: UUID) -> bool:
        """Delete a rate case."""
        pass

    @abstractmethod
    async def count(self) -> int:
        """Count total rate cases."""
        pass


class CostStudyRepository(ABC):
    """Repository interface for CostStudy entities."""

    @abstractmethod
    async def save(self, cost_study: CostStudy) -> CostStudy:
        """Save a cost study."""
        pass

    @abstractmethod
    async def find_by_id(self, cost_study_id: UUID) -> Optional[CostStudy]:
        """Find a cost study by ID."""
        pass

    @abstractmethod
    async def find_by_rate_case(self, rate_case_id: UUID) -> List[CostStudy]:
        """Find cost studies by rate case ID."""
        pass

    @abstractmethod
    async def find_by_author(self, author: str, skip: int = 0, limit: int = 100) -> List[CostStudy]:
        """Find cost studies by author."""
        pass

    @abstractmethod
    async def find_by_review_status(self, status: str, skip: int = 0, limit: int = 100) -> List[CostStudy]:
        """Find cost studies by review status."""
        pass

    @abstractmethod
    async def update(self, cost_study: CostStudy) -> CostStudy:
        """Update a cost study."""
        pass

    @abstractmethod
    async def delete(self, cost_study_id: UUID) -> bool:
        """Delete a cost study."""
        pass

    @abstractmethod
    async def count(self) -> int:
        """Count total cost studies."""
        pass


class AnalysisRepository(ABC):
    """Repository interface for Analysis entities."""

    @abstractmethod
    async def save(self, analysis: Analysis) -> Analysis:
        """Save an analysis."""
        pass

    @abstractmethod
    async def find_by_id(self, analysis_id: UUID) -> Optional[Analysis]:
        """Find an analysis by ID."""
        pass

    @abstractmethod
    async def find_by_rate_case(self, rate_case_id: UUID) -> List[Analysis]:
        """Find analyses by rate case ID."""
        pass

    @abstractmethod
    async def find_by_cost_study(self, cost_study_id: UUID) -> List[Analysis]:
        """Find analyses by cost study ID."""
        pass

    @abstractmethod
    async def find_by_provider(self, provider: str, skip: int = 0, limit: int = 100) -> List[Analysis]:
        """Find analyses by provider."""
        pass

    @abstractmethod
    async def update(self, analysis: Analysis) -> Analysis:
        """Update an analysis."""
        pass

    @abstractmethod
    async def delete(self, analysis_id: UUID) -> bool:
        """Delete an analysis."""
        pass

    @abstractmethod
    async def count(self) -> int:
        """Count total analyses."""
        pass


class UserRepository(ABC):
    """Repository interface for User entities."""

    @abstractmethod
    async def save(self, user: User) -> User:
        """Save a user."""
        pass

    @abstractmethod
    async def find_by_id(self, user_id: UUID) -> Optional[User]:
        """Find a user by ID."""
        pass

    @abstractmethod
    async def find_by_email(self, email: str) -> Optional[User]:
        """Find a user by email."""
        pass

    @abstractmethod
    async def find_by_username(self, username: str) -> Optional[User]:
        """Find a user by username."""
        pass

    @abstractmethod
    async def find_all(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Find all users with pagination."""
        pass

    @abstractmethod
    async def find_active_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Find active users."""
        pass

    @abstractmethod
    async def update(self, user: User) -> User:
        """Update a user."""
        pass

    @abstractmethod
    async def delete(self, user_id: UUID) -> bool:
        """Delete a user."""
        pass

    @abstractmethod
    async def count(self) -> int:
        """Count total users."""
        pass


class AuditLogRepository(ABC):
    """Repository interface for AuditLog entities."""

    @abstractmethod
    async def save(self, audit_log: AuditLog) -> AuditLog:
        """Save an audit log entry."""
        pass

    @abstractmethod
    async def find_by_user(self, user_id: UUID, skip: int = 0, limit: int = 100) -> List[AuditLog]:
        """Find audit logs by user ID."""
        pass

    @abstractmethod
    async def find_by_resource(self, resource_type: str, resource_id: UUID, skip: int = 0, limit: int = 100) -> List[AuditLog]:
        """Find audit logs by resource."""
        pass

    @abstractmethod
    async def find_by_action(self, action: str, skip: int = 0, limit: int = 100) -> List[AuditLog]:
        """Find audit logs by action."""
        pass

    @abstractmethod
    async def find_recent(self, hours: int = 24) -> List[AuditLog]:
        """Find recent audit logs within specified hours."""
        pass

    @abstractmethod
    async def count(self) -> int:
        """Count total audit log entries."""
        pass