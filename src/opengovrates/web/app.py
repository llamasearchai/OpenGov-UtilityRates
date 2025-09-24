"""FastAPI web application for OpenRates."""

from contextlib import asynccontextmanager
from typing import List

import uvicorn
from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

from ..api.router import api_router
from ..core.config import get_settings
from ..core.database import DatabaseManager
from ..services.agent_service import AgentService
from ..storage.item_storage import ItemStorage
from ..domain.value_objects import StateCode, AnalysisType, CustomerClass, UtilityType


# Pydantic models
class ItemCreate(BaseModel):
    name: str
    description: str

class Item(ItemCreate):
    id: str
    created_at: str
    updated_at: str

class AnalysisRequest(BaseModel):
    prompt: str
    model: str = "ollama"

class AnalysisResponse(BaseModel):
    result: dict
    provider: str
    model: str


class StateSpecificAnalysisRequest(BaseModel):
    prompt: str
    state: StateCode
    analysis_type: AnalysisType
    utility_type: UtilityType
    context: Optional[dict] = None


class MultiStateComparisonRequest(BaseModel):
    prompt: str
    states: List[StateCode]
    comparison_type: str
    include_benchmarks: bool = True


class RateCaseRequest(BaseModel):
    name: str
    description: str
    case_number: Optional[str] = None
    utility_name: str
    utility_type: UtilityType
    state: StateCode
    customer_classes: List[CustomerClass]
    rate_components: List[str]


class CostStudyRequest(BaseModel):
    title: str
    content: str
    methodology: str
    rate_case_id: Optional[str] = None
    customer_class_allocations: dict
    rate_component_breakdown: dict


class AnalysisListResponse(BaseModel):
    analyses: List[dict]
    total_count: int
    page: int
    page_size: int


# FastAPI app
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    print("Starting OpenRates FastAPI application...")
    yield
    # Shutdown
    print("Shutting down OpenRates FastAPI application...")

app = FastAPI(
    title="OpenRates API",
    description="Domain-specific API for rates management",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router)

# Dependencies
def get_db_manager():
    return DatabaseManager()

def get_item_storage():
    return ItemStorage()

def get_agent_service():
    return AgentService()


# Routes

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "OpenRates",
        "version": "1.0.0",
        "description": "Domain-specific API for rates management",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "OpenRates",
        "version": "1.0.0"
    }

@app.get("/api/items", response_model=List[Item])
async def list_items(
    limit: int = Query(10, ge=1, le=100, description="Number of items to return"),
    offset: int = Query(0, ge=0, description="Number of items to skip"),
    storage: ItemStorage = Depends(get_item_storage)
):
    """List items with pagination."""
    try:
        items = storage.list_items(limit=limit, offset=offset)
        return items
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/items", response_model=Item)
async def create_item(
    item: ItemCreate,
    storage: ItemStorage = Depends(get_item_storage)
):
    """Create a new item."""
    try:
        from ..models.item import ItemCreate as ItemCreateModel
        from datetime import datetime
        from uuid import uuid4

        # Create item model
        item_create = ItemCreateModel(
            name=item.name,
            description=item.description
        )
        created_item = storage.create_item(item_create)
        return created_item
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/items/{item_id}", response_model=Item)
async def get_item(
    item_id: str,
    storage: ItemStorage = Depends(get_item_storage)
):
    """Get a specific item by ID."""
    try:
        item = storage.get_item(item_id)
        if not item:
            raise HTTPException(status_code=404, detail="Item not found")
        return item
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/api/items/{item_id}", response_model=Item)
async def update_item(
    item_id: str,
    item_update: ItemCreate,
    storage: ItemStorage = Depends(get_item_storage)
):
    """Update an existing item."""
    try:
        updates = {
            "name": item_update.name,
            "description": item_update.description,
            "updated_at": "2024-01-15T10:00:00"
        }
        updated = storage.update_item(item_id, updates)
        if not updated:
            raise HTTPException(status_code=404, detail="Item not found")
        return storage.get_item(item_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/items/{item_id}")
async def delete_item(
    item_id: str,
    storage: ItemStorage = Depends(get_item_storage)
):
    """Delete an item."""
    try:
        deleted = storage.delete_item(item_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Item not found")
        return {"message": "Item deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/analysis", response_model=AnalysisResponse)
async def run_analysis(
    request: AnalysisRequest,
    agent_service: AgentService = Depends(get_agent_service)
):
    """Run AI analysis on given prompt."""
    try:
        import asyncio
        result = await agent_service.run_analysis(
            request.prompt,
            model=request.model
        )
        return AnalysisResponse(
            result=result,
            provider=result.get("provider", "unknown"),
            model=result.get("model", request.model)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/stats")
async def get_stats(
    db_manager: DatabaseManager = Depends(get_db_manager)
):
    """Get database and system statistics."""
    try:
        # This would need to be implemented based on specific domain
        return {
            "service": "OpenRates",
            "version": "2.0.0",
            "items_count": 0,
            "last_updated": "2024-01-15T10:00:00",
            "supported_states": ["IN", "OH", "CA"],
            "total_agents": 4,
            "analysis_types": ["cost_of_service", "rate_impact", "regulatory_compliance"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/analysis/state-specific")
async def run_state_specific_analysis(
    request: StateSpecificAnalysisRequest,
    agent_service: AgentService = Depends(get_agent_service)
):
    """Run state-specific AI analysis."""
    try:
        result = await agent_service.run_state_specific_analysis(
            prompt=request.prompt,
            state=request.state,
            context=request.context
        )

        return {
            "result": result,
            "state": request.state.value,
            "analysis_type": request.analysis_type.value,
            "utility_type": request.utility_type.value
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/analysis/multi-state")
async def run_multi_state_comparison(
    request: MultiStateComparisonRequest,
    agent_service: AgentService = Depends(get_agent_service)
):
    """Run multi-state comparison analysis."""
    try:
        result = await agent_service.run_multi_state_comparison(
            prompt=request.prompt,
            states=request.states
        )

        return {
            "result": result,
            "states_compared": [s.value for s in request.states],
            "comparison_type": request.comparison_type,
            "include_benchmarks": request.include_benchmarks
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/analysis")
async def list_analyses(
    state: Optional[StateCode] = Query(None, description="Filter by state"),
    analysis_type: Optional[AnalysisType] = Query(None, description="Filter by analysis type"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    agent_service: AgentService = Depends(get_agent_service)
):
    """List analyses with filtering and pagination."""
    try:
        # This would typically query a database
        # For now, return mock data
        analyses = [
            {
                "id": "1",
                "state": "CA",
                "analysis_type": "cost_of_service",
                "provider": "openai-agents",
                "model": "gpt-4",
                "created_at": "2024-01-15T10:00:00"
            },
            {
                "id": "2",
                "state": "IN",
                "analysis_type": "rate_impact",
                "provider": "openai-agents",
                "model": "gpt-4",
                "created_at": "2024-01-15T11:00:00"
            }
        ]

        # Apply filters
        filtered_analyses = analyses
        if state:
            filtered_analyses = [a for a in filtered_analyses if a["state"] == state.value]
        if analysis_type:
            filtered_analyses = [a for a in filtered_analyses if a["analysis_type"] == analysis_type.value]

        # Pagination
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_analyses = filtered_analyses[start_idx:end_idx]

        return AnalysisListResponse(
            analyses=paginated_analyses,
            total_count=len(filtered_analyses),
            page=page,
            page_size=page_size
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/agents")
async def list_agents(
    agent_service: AgentService = Depends(get_agent_service)
):
    """List available AI agents."""
    try:
        agents = await agent_service.list_available_agents()
        return agents
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/states/{state}/requirements")
async def get_state_requirements(
    state: StateCode
):
    """Get state-specific requirements."""
    try:
        from ..domain.value_objects import StateSpecificRequirements

        if state == StateCode.IN:
            requirements = StateSpecificRequirements.get_indiana_requirements()
        elif state == StateCode.OH:
            requirements = StateSpecificRequirements.get_ohio_requirements()
        elif state == StateCode.CA:
            requirements = StateSpecificRequirements.get_california_requirements()
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported state: {state}")

        return requirements.dict()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/rate-cases")
async def create_rate_case(
    request: RateCaseRequest,
    agent_service: AgentService = Depends(get_agent_service)
):
    """Create a new rate case."""
    try:
        # This would typically save to database
        # For now, return mock response
        return {
            "id": "rate-case-1",
            "name": request.name,
            "description": request.description,
            "state": request.state.value,
            "utility_name": request.utility_name,
            "utility_type": request.utility_type.value,
            "customer_classes": [cc.value for cc in request.customer_classes],
            "status": "created",
            "created_at": "2024-01-15T10:00:00"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/cost-studies")
async def create_cost_study(
    request: CostStudyRequest,
    agent_service: AgentService = Depends(get_agent_service)
):
    """Create a new cost study."""
    try:
        # This would typically save to database
        # For now, return mock response
        return {
            "id": "cost-study-1",
            "title": request.title,
            "methodology": request.methodology,
            "rate_case_id": request.rate_case_id,
            "customer_class_allocations": request.customer_class_allocations,
            "rate_component_breakdown": request.rate_component_breakdown,
            "status": "created",
            "created_at": "2024-01-15T10:00:00"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Development server
if __name__ == "__main__":
    settings = get_settings()
    uvicorn.run(
        "app:app",
        host=settings.datasette_host,
        port=settings.datasette_port + 1,  # Use next port
        reload=True,
        log_level="info"
    )