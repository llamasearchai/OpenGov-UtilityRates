"""Version 1 API routes."""

from fastapi import APIRouter

from .auth import router as auth_router
from .rate_cases import router as rate_cases_router
from .cost_studies import router as cost_studies_router
from .analyses import router as analyses_router
from .users import router as users_router
from .audit import router as audit_router
from .stats import router as stats_router

# V1 API router
api_router = APIRouter(prefix="/v1")

# Include all route modules
api_router.include_router(auth_router, prefix="/auth", tags=["Authentication"])
api_router.include_router(rate_cases_router, prefix="/rate-cases", tags=["Rate Cases"])
api_router.include_router(cost_studies_router, prefix="/cost-studies", tags=["Cost Studies"])
api_router.include_router(analyses_router, prefix="/analyses", tags=["Analyses"])
api_router.include_router(users_router, prefix="/users", tags=["Users"])
api_router.include_router(audit_router, prefix="/audit", tags=["Audit"])
api_router.include_router(stats_router, prefix="/stats", tags=["Statistics"])