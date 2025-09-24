"""Domain entities for OpenRates."""

from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

from .value_objects import (
    UserRole, StateCode, CustomerClass, RateComponent, CostAllocationMethod,
    RegulatoryBody, UtilityType, AnalysisType, StateSpecificRequirements
)


class BaseEntity(BaseModel):
    """Base entity with common fields."""

    id: UUID = Field(default_factory=uuid4, description="Unique entity identifier")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")

    def update_timestamp(self) -> None:
        """Update the updated_at timestamp."""
        self.updated_at = datetime.utcnow()


class CostStudy(BaseEntity):
    """Domain entity for CostStudy - represents a cost-of-service study."""

    title: str = Field(..., min_length=1, max_length=255, description="Cost study title")
    content: str = Field(..., description="Full content of the cost study")
    methodology: str = Field(..., description="Methodology used for the study")
    rate_case_id: Optional[UUID] = Field(None, description="Associated rate case ID")
    author: str = Field(..., description="Author of the cost study")
    review_status: str = Field(default="draft", description="Review status")
    version: int = Field(default=1, description="Version number")

    class Config:
        from_attributes = True

    def increment_version(self) -> None:
        """Increment the version number."""
        self.version += 1
        self.update_timestamp()

    def mark_for_review(self) -> None:
        """Mark the cost study for review."""
        self.review_status = "pending_review"
        self.update_timestamp()

    def approve_review(self) -> None:
        """Approve the cost study review."""
        self.review_status = "approved"
        self.update_timestamp()


class Analysis(BaseEntity):
    """Domain entity for Analysis - represents an AI analysis result."""

    prompt: str = Field(..., description="Analysis prompt/question")
    result: str = Field(..., description="Analysis result content")
    provider: str = Field(..., description="AI provider used (openai, ollama, etc.)")
    model: str = Field(..., description="AI model used")
    confidence_score: Optional[float] = Field(None, ge=0.0, le=1.0, description="Confidence score")
    analysis_metadata: dict = Field(default_factory=dict, description="Additional metadata")
    rate_case_id: Optional[UUID] = Field(None, description="Associated rate case ID")
    cost_study_id: Optional[UUID] = Field(None, description="Associated cost study ID")

    class Config:
        from_attributes = True


class User(BaseEntity):
    """Domain entity for User - represents a system user."""

    email: str = Field(..., description="User email address")
    username: str = Field(..., min_length=3, max_length=50, description="Username")
    full_name: str = Field(..., description="Full name")
    hashed_password: str = Field(..., description="Hashed password")
    is_active: bool = Field(default=True, description="Whether user is active")
    is_superuser: bool = Field(default=False, description="Whether user is superuser")
    role: UserRole = Field(default=UserRole.USER, description="User role")
    last_login: Optional[datetime] = Field(None, description="Last login timestamp")

    class Config:
        from_attributes = True

    def update_last_login(self) -> None:
        """Update the last login timestamp."""
        self.last_login = datetime.utcnow()
        self.update_timestamp()

    def deactivate(self) -> None:
        """Deactivate the user."""
        self.is_active = False
        self.update_timestamp()

    def activate(self) -> None:
        """Activate the user."""
        self.is_active = True
        self.update_timestamp()


class AuditLog(BaseEntity):
    """Domain entity for AuditLog - tracks system activities."""

    user_id: Optional[UUID] = Field(None, description="User who performed the action")
    action: str = Field(..., description="Action performed")
    resource_type: str = Field(..., description="Type of resource affected")
    resource_id: Optional[UUID] = Field(None, description="ID of affected resource")
    details: dict = Field(default_factory=dict, description="Additional action details")
    ip_address: Optional[str] = Field(None, description="IP address of the request")
    user_agent: Optional[str] = Field(None, description="User agent string")

    class Config:
        from_attributes = True


class RateCase(BaseEntity):
    """Domain entity for RateCase - represents a utility rate case."""

    name: str = Field(..., min_length=1, max_length=255, description="Rate case name")
    description: str = Field(..., description="Detailed description of the rate case")
    case_number: Optional[str] = Field(None, description="Official case number")
    utility_name: str = Field(..., description="Name of the utility company")
    utility_type: UtilityType = Field(..., description="Type of utility (electric, gas, etc.)")
    filing_date: Optional[datetime] = Field(None, description="Date the case was filed")
    status: str = Field(default="draft", description="Current status of the case")
    priority: str = Field(default="medium", description="Priority level")
    state: StateCode = Field(..., description="Two-letter state code (IN, OH, CA)")
    state_requirements: StateSpecificRequirements = Field(..., description="State-specific requirements")
    regulatory_body: RegulatoryBody = Field(..., description="State regulatory body")
    customer_classes: List[CustomerClass] = Field(default_factory=list, description="Customer classes affected")
    rate_components: List[RateComponent] = Field(default_factory=list, description="Rate components involved")
    cost_allocation_method: CostAllocationMethod = Field(default=CostAllocationMethod.EMBEDDED_COST, description="Cost allocation methodology")

    class Config:
        from_attributes = True

    def mark_as_submitted(self) -> None:
        """Mark the rate case as submitted."""
        self.status = "submitted"
        self.update_timestamp()

    def mark_as_approved(self) -> None:
        """Mark the rate case as approved."""
        self.status = "approved"
        self.update_timestamp()

    def mark_as_rejected(self) -> None:
        """Mark the rate case as rejected."""
        self.status = "rejected"
        self.update_timestamp()

    def validate_state_requirements(self) -> bool:
        """Validate that the rate case meets state-specific requirements."""
        required_elements = self.state_requirements.required_elements
        # Implementation would check that all required elements are present
        return len(required_elements) > 0


class CostStudy(BaseEntity):
    """Domain entity for CostStudy - represents a cost-of-service study."""

    title: str = Field(..., min_length=1, max_length=255, description="Cost study title")
    content: str = Field(..., description="Full content of the cost study")
    methodology: str = Field(..., description="Methodology used for the study")
    cost_allocation_method: CostAllocationMethod = Field(..., description="Cost allocation methodology")
    rate_case_id: Optional[UUID] = Field(None, description="Associated rate case ID")
    author: str = Field(..., description="Author of the cost study")
    review_status: str = Field(default="draft", description="Review status")
    version: int = Field(default=1, description="Version number")
    customer_class_allocations: Dict[CustomerClass, float] = Field(default_factory=dict, description="Cost allocations by customer class")
    rate_component_breakdown: Dict[RateComponent, float] = Field(default_factory=dict, description="Cost breakdown by rate component")

    class Config:
        from_attributes = True

    def increment_version(self) -> None:
        """Increment the version number."""
        self.version += 1
        self.update_timestamp()

    def mark_for_review(self) -> None:
        """Mark the cost study for review."""
        self.review_status = "pending_review"
        self.update_timestamp()

    def approve_review(self) -> None:
        """Approve the cost study review."""
        self.review_status = "approved"
        self.update_timestamp()


class Analysis(BaseEntity):
    """Domain entity for Analysis - represents an AI analysis result."""

    prompt: str = Field(..., description="Analysis prompt/question")
    result: str = Field(..., description="Analysis result content")
    provider: str = Field(..., description="AI provider used (openai, ollama, openai-agents)")
    model: str = Field(..., description="AI model used")
    confidence_score: Optional[float] = Field(None, ge=0.0, le=1.0, description="Confidence score")
    analysis_metadata: dict = Field(default_factory=dict, description="Additional metadata")
    analysis_type: AnalysisType = Field(..., description="Type of analysis performed")
    rate_case_id: Optional[UUID] = Field(None, description="Associated rate case ID")
    cost_study_id: Optional[UUID] = Field(None, description="Associated cost study ID")
    state: StateCode = Field(..., description="State the analysis applies to")
    customer_classes: List[CustomerClass] = Field(default_factory=list, description="Customer classes analyzed")
    rate_components: List[RateComponent] = Field(default_factory=list, description="Rate components analyzed")

    class Config:
        from_attributes = True


class User(BaseEntity):
    """Domain entity for User - represents a system user."""

    email: str = Field(..., description="User email address")
    username: str = Field(..., min_length=3, max_length=50, description="Username")
    full_name: str = Field(..., description="Full name")
    hashed_password: str = Field(..., description="Hashed password")
    is_active: bool = Field(default=True, description="Whether user is active")
    is_superuser: bool = Field(default=False, description="Whether user is superuser")
    role: UserRole = Field(default=UserRole.USER, description="User role")
    last_login: Optional[datetime] = Field(None, description="Last login timestamp")
    preferred_states: List[StateCode] = Field(default_factory=list, description="User's preferred states for analysis")

    class Config:
        from_attributes = True

    def update_last_login(self) -> None:
        """Update the last login timestamp."""
        self.last_login = datetime.utcnow()
        self.update_timestamp()

    def deactivate(self) -> None:
        """Deactivate the user."""
        self.is_active = False
        self.update_timestamp()

    def activate(self) -> None:
        """Activate the user."""
        self.is_active = True
        self.update_timestamp()


class AuditLog(BaseEntity):
    """Domain entity for AuditLog - tracks system activities."""

    user_id: Optional[UUID] = Field(None, description="User who performed the action")
    action: str = Field(..., description="Action performed")
    resource_type: str = Field(..., description="Type of resource affected")
    resource_id: Optional[UUID] = Field(None, description="ID of affected resource")
    details: dict = Field(default_factory=dict, description="Additional action details")
    ip_address: Optional[str] = Field(None, description="IP address of the request")
    user_agent: Optional[str] = Field(None, description="User agent string")
    state: Optional[StateCode] = Field(None, description="State context for the action")

    class Config:
        from_attributes = True


class MultiStateComparison(BaseEntity):
    """Domain entity for MultiStateComparison - represents comparisons across states."""

    title: str = Field(..., description="Comparison title")
    description: str = Field(..., description="Comparison description")
    states_involved: List[StateCode] = Field(..., description="States being compared")
    comparison_type: str = Field(..., description="Type of comparison (rates, regulations, etc.)")
    analysis_results: dict = Field(default_factory=dict, description="Results of the comparison")
    benchmark_data: dict = Field(default_factory=dict, description="Benchmark data for comparison")
    recommendations: List[str] = Field(default_factory=list, description="Recommendations from comparison")
    author: str = Field(..., description="Author of the comparison")

    class Config:
        from_attributes = True