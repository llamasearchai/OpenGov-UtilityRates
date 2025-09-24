"""API routes for the OpenGov Rates application."""

from fastapi import APIRouter

from .v1 import api_router as v1_router

# Main API router
api_router = APIRouter(prefix="/api")

# Include versioned routers
api_router.include_router(v1_router)

# Health check endpoint
@api_router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": "1.0.0"}