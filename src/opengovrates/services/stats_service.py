"""Statistics service for system and business metrics."""

from typing import Dict, List
from collections import defaultdict

from sqlalchemy import func
from sqlalchemy.ext.asyncio import AsyncSession

from opengovrates.domain.value_objects import CasePriority, CaseStatus
from opengovrates.api.schemas import RateCaseStats, SystemStats
from opengovrates.utils.logging import get_logger

logger = get_logger(__name__)


class StatsService:
    """Service for generating system and business statistics."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_system_stats(self) -> SystemStats:
        """Get comprehensive system statistics."""
        try:
            from opengovrates.infrastructure.database.models import (
                RateCaseModel,
                CostStudyModel,
                AnalysisModel,
                UserModel,
            )

            # Count entities
            rate_cases_count = await self._count_entities(RateCaseModel)
            cost_studies_count = await self._count_entities(CostStudyModel)
            analyses_count = await self._count_entities(AnalysisModel)
            users_count = await self._count_entities(UserModel)            # Database size (simplified - would need actual DB size query)
            database_size = None  # TODO: Implement actual DB size calculation

            # Uptime (simplified - would need actual uptime tracking)
            uptime = None  # TODO: Implement uptime tracking

            return SystemStats(
                rate_cases_count=rate_cases_count,
                cost_studies_count=cost_studies_count,
                analyses_count=analyses_count,
                users_count=users_count,
                database_size=database_size,
                uptime=uptime,
            )

        except Exception as e:
            logger.error(f"Error getting system stats: {e}")
            raise

    async def get_rate_case_stats(self) -> RateCaseStats:
        """Get rate case specific statistics."""
        try:
            from opengovrates.infrastructure.database.models import RateCaseModel

            # Total cases
            total_cases = await self._count_entities(RateCaseModel)

            # Cases by status
            cases_by_status = await self._group_by_field(RateCaseModel, RateCaseModel.status)

            # Cases by priority
            cases_by_priority = await self._group_by_field(RateCaseModel, RateCaseModel.priority)

            # Cases by utility
            cases_by_utility = await self._group_by_field(RateCaseModel, RateCaseModel.utility_name)

            # Cases by state
            cases_by_state = await self._group_by_field(RateCaseModel, RateCaseModel.state)

            # Recent activity (simplified - last 30 days)
            recent_activity = []  # TODO: Implement recent activity tracking

            return RateCaseStats(
                total_cases=total_cases,
                cases_by_status=cases_by_status,
                cases_by_priority=cases_by_priority,
                cases_by_utility=cases_by_utility,
                recent_activity=recent_activity,
            )

        except Exception as e:
            logger.error(f"Error getting rate case stats: {e}")
            raise

    async def _count_entities(self, model) -> int:
        """Count total entities for a model."""
        result = await self.db.execute(
            self.db.query(func.count(model.id))
        )
        return result.scalar()

    async def _group_by_field(self, model, field) -> Dict[str, int]:
        """Group entities by a field and count occurrences."""
        result = await self.db.execute(
            self.db.query(field, func.count(model.id)).group_by(field)
        )

        counts = {}
        for value, count in result:
            # Convert enum values to strings for JSON serialization
            if hasattr(value, 'value'):
                key = value.value
            else:
                key = str(value)
            counts[key] = count

        return counts

    async def get_user_stats(self) -> Dict:
        """Get user-related statistics."""
        try:
            from opengovrates.infrastructure.database.models import UserModel

            # User counts by role
            users_by_role = await self._group_by_field(UserModel, UserModel.role)

            # Active vs inactive users
            result = await self.db.execute(
                self.db.query(UserModel.is_active, func.count(UserModel.id))
                .group_by(UserModel.is_active)
            )

            active_inactive = {}
            for is_active, count in result:
                key = "active" if is_active else "inactive"
                active_inactive[key] = count

            return {
                "users_by_role": users_by_role,
                "active_inactive": active_inactive,
            }

        except Exception as e:
            logger.error(f"Error getting user stats: {e}")
            raise

    async def get_activity_stats(self, days: int = 30) -> Dict:
        """Get activity statistics for the last N days."""
        try:
            from opengovrates.infrastructure.database.models import AuditLogModel
            from datetime import datetime, timedelta

            since_date = datetime.utcnow() - timedelta(days=days)

            # Activity by action
            result = await self.db.execute(
                self.db.query(AuditLogModel.action, func.count(AuditLogModel.id))
                .filter(AuditLogModel.created_at >= since_date)
                .group_by(AuditLogModel.action)
            )

            activity_by_action = {action: count for action, count in result}

            # Daily activity counts
            result = await self.db.execute(
                self.db.query(
                    func.date(AuditLogModel.created_at),
                    func.count(AuditLogModel.id)
                )
                .filter(AuditLogModel.created_at >= since_date)
                .group_by(func.date(AuditLogModel.created_at))
                .order_by(func.date(AuditLogModel.created_at))
            )

            daily_activity = [{"date": str(date), "count": count} for date, count in result]

            return {
                "activity_by_action": activity_by_action,
                "daily_activity": daily_activity,
                "period_days": days,
            }

        except Exception as e:
            logger.error(f"Error getting activity stats: {e}")
            raise