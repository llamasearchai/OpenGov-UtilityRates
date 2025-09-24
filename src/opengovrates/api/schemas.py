"""API schemas and data transfer objects."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, validator

from ..domain.value_objects import CasePriority, CaseStatus, ReviewStatus, UserRole, StateCode


# RateCase Schemas
class RateCaseBase(BaseModel):
    """Base schema for RateCase."""

    name: str = Field(..., min_length=1, max_length=255, description="Rate case name")
    description: str = Field(..., min_length=1, description="Detailed description")
    case_number: Optional[str] = Field(None, description="Official case number")
    utility_name: str = Field(..., min_length=1, max_length=255, description="Utility company name")
    filing_date: Optional[datetime] = Field(None, description="Case filing date")
    status: CaseStatus = Field(default=CaseStatus.DRAFT, description="Case status")
    priority: CasePriority = Field(default=CasePriority.MEDIUM, description="Case priority")
    state: StateCode = Field(..., description="Two-letter state code (IN, OH, CA)")


class RateCaseCreate(RateCaseBase):
    """Schema for creating a new rate case."""
    pass


class RateCaseUpdate(BaseModel):
    """Schema for updating an existing rate case."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, min_length=1)
    case_number: Optional[str] = Field(None)
    utility_name: Optional[str] = Field(None, min_length=1, max_length=255)
    filing_date: Optional[datetime] = Field(None)
    status: Optional[CaseStatus] = Field(None)
    priority: Optional[CasePriority] = Field(None)
    state: Optional[StateCode] = Field(None)


class RateCaseResponse(RateCaseBase):
    """Schema for rate case response."""

    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RateCaseListResponse(BaseModel):
    """Schema for paginated rate case list response."""

    items: List[RateCaseResponse]
    total: int
    page: int
    size: int
    pages: int


# CostStudy Schemas
class CostStudyBase(BaseModel):
    """Base schema for CostStudy."""

    title: str = Field(..., min_length=1, max_length=255, description="Cost study title")
    content: str = Field(..., min_length=1, description="Full cost study content")
    methodology: str = Field(..., min_length=1, description="Methodology description")
    rate_case_id: Optional[UUID] = Field(None, description="Associated rate case ID")
    author: str = Field(..., min_length=1, max_length=255, description="Study author")


class CostStudyCreate(CostStudyBase):
    """Schema for creating a new cost study."""
    pass


class CostStudyUpdate(BaseModel):
    """Schema for updating an existing cost study."""

    title: Optional[str] = Field(None, min_length=1, max_length=255)
    content: Optional[str] = Field(None, min_length=1)
    methodology: Optional[str] = Field(None, min_length=1)
    rate_case_id: Optional[UUID] = Field(None)
    author: Optional[str] = Field(None, min_length=1, max_length=255)
    review_status: Optional[ReviewStatus] = Field(None)


class CostStudyResponse(CostStudyBase):
    """Schema for cost study response."""

    id: UUID
    review_status: ReviewStatus
    version: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CostStudyListResponse(BaseModel):
    """Schema for paginated cost study list response."""

    items: List[CostStudyResponse]
    total: int
    page: int
    size: int
    pages: int


# Analysis Schemas
class AnalysisBase(BaseModel):
    """Base schema for Analysis."""

    prompt: str = Field(..., min_length=1, description="Analysis prompt/question")
    result: str = Field(..., min_length=1, description="Analysis result")
    provider: str = Field(..., min_length=1, max_length=50, description="AI provider")
    model: str = Field(..., min_length=1, max_length=100, description="AI model")
    confidence_score: Optional[float] = Field(None, ge=0.0, le=1.0, description="Confidence score")
    metadata: dict = Field(default_factory=dict, description="Additional metadata")
    rate_case_id: Optional[UUID] = Field(None, description="Associated rate case ID")
    cost_study_id: Optional[UUID] = Field(None, description="Associated cost study ID")


class AnalysisCreate(BaseModel):
    """Schema for creating a new analysis."""

    prompt: str = Field(..., min_length=1, description="Analysis prompt/question")
    provider: str = Field(default="openai", min_length=1, max_length=50, description="AI provider")
    model: Optional[str] = Field(None, description="AI model (optional, uses default)")
    rate_case_id: Optional[UUID] = Field(None, description="Associated rate case ID")
    cost_study_id: Optional[UUID] = Field(None, description="Associated cost study ID")


class AnalysisUpdate(BaseModel):
    """Schema for updating an existing analysis."""

    result: Optional[str] = Field(None, min_length=1)
    confidence_score: Optional[float] = Field(None, ge=0.0, le=1.0)
    metadata: Optional[dict] = Field(None)


class AnalysisResponse(AnalysisBase):
    """Schema for analysis response."""

    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AnalysisListResponse(BaseModel):
    """Schema for paginated analysis list response."""

    items: List[AnalysisResponse]
    total: int
    page: int
    size: int
    pages: int


# User Schemas
class UserBase(BaseModel):
    """Base schema for User."""

    email: EmailStr = Field(..., description="User email address")
    username: str = Field(..., min_length=3, max_length=50, description="Username")
    full_name: str = Field(..., min_length=1, max_length=255, description="Full name")
    role: UserRole = Field(default=UserRole.USER, description="User role")


class UserCreate(UserBase):
    """Schema for creating a new user."""

    password: str = Field(..., min_length=8, description="User password")


class UserUpdate(BaseModel):
    """Schema for updating an existing user."""

    email: Optional[EmailStr] = Field(None)
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    full_name: Optional[str] = Field(None, min_length=1, max_length=255)
    role: Optional[UserRole] = Field(None)
    is_active: Optional[bool] = Field(None)
    password: Optional[str] = Field(None, min_length=8)


class UserResponse(UserBase):
    """Schema for user response."""

    id: UUID
    is_active: bool
    is_superuser: bool
    last_login: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserListResponse(BaseModel):
    """Schema for paginated user list response."""

    items: List[UserResponse]
    total: int
    page: int
    size: int
    pages: int


# Authentication Schemas
class Token(BaseModel):
    """Schema for authentication token."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: dict


class TokenData(BaseModel):
    """Schema for token payload data."""

    username: Optional[str] = None
    user_id: Optional[UUID] = None
    role: Optional[str] = None


class LoginRequest(BaseModel):
    """Schema for login request."""

    username: str = Field(..., description="Username or email")
    password: str = Field(..., description="Password")


class RefreshTokenRequest(BaseModel):
    """Schema for refresh token request."""

    refresh_token: str = Field(..., description="Refresh token")


class PasswordResetRequest(BaseModel):
    """Schema for password reset request."""

    email: EmailStr = Field(..., description="User email")


class PasswordResetConfirm(BaseModel):
    """Schema for password reset confirmation."""

    token: str = Field(..., description="Reset token")
    new_password: str = Field(..., min_length=8, description="New password")


# Audit Log Schemas
class AuditLogResponse(BaseModel):
    """Schema for audit log response."""

    id: UUID
    user_id: Optional[UUID]
    action: str
    resource_type: str
    resource_id: Optional[UUID]
    details: dict
    ip_address: Optional[str]
    user_agent: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class AuditLogListResponse(BaseModel):
    """Schema for paginated audit log list response."""

    items: List[AuditLogResponse]
    total: int
    page: int
    size: int
    pages: int


# Generic Response Schemas
class APIResponse(BaseModel):
    """Generic API response schema."""

    success: bool = Field(default=True, description="Operation success status")
    message: Optional[str] = Field(None, description="Response message")
    data: Optional[dict] = Field(None, description="Response data")


class ErrorResponse(BaseModel):
    """Error response schema."""

    success: bool = Field(default=False, description="Operation success status")
    error: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(None, description="Error code")
    details: Optional[dict] = Field(None, description="Error details")


class PaginationParams(BaseModel):
    """Schema for pagination parameters."""

    page: int = Field(default=1, ge=1, description="Page number")
    size: int = Field(default=10, ge=1, le=100, description="Page size")


# Statistics Schemas
class SystemStats(BaseModel):
    """Schema for system statistics."""

    rate_cases_count: int
    cost_studies_count: int
    analyses_count: int
    users_count: int
    database_size: Optional[str] = None
    uptime: Optional[str] = None


class RateCaseStats(BaseModel):
    """Schema for rate case statistics."""

    total_cases: int
    cases_by_status: dict
    cases_by_priority: dict
    cases_by_utility: dict
    # Optional extension: cases by state for jurisdictions
    # Leaving schema backward compatible; add when consumed by clients
    # cases_by_state: Optional[dict] = None
    recent_activity: List[dict]


# Search and Filter Schemas
class SearchFilters(BaseModel):
    """Schema for search and filter parameters."""

    query: Optional[str] = Field(None, description="Search query")
    status: Optional[str] = Field(None, description="Filter by status")
    priority: Optional[str] = Field(None, description="Filter by priority")
    utility: Optional[str] = Field(None, description="Filter by utility")
    date_from: Optional[datetime] = Field(None, description="Filter from date")
    date_to: Optional[datetime] = Field(None, description="Filter to date")
    author: Optional[str] = Field(None, description="Filter by author")
    provider: Optional[str] = Field(None, description="Filter by AI provider")
    state: Optional[StateCode] = Field(None, description="Filter by state code")


# File Upload Schemas
class FileUploadResponse(BaseModel):
    """Schema for file upload response."""

    filename: str
    file_url: str
    file_size: int
    content_type: str
    uploaded_at: datetime


class FileInfo(BaseModel):
    """Schema for file information."""

    id: str
    filename: str
    file_url: str
    file_size: int
    content_type: str
    uploaded_at: datetime
    uploaded_by: UUID