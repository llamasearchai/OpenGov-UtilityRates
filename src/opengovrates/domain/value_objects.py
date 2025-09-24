"""Value objects for the domain."""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, validator


class CaseStatus(str, Enum):
    """Enumeration of possible rate case statuses."""

    DRAFT = "draft"
    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    ARCHIVED = "archived"


class CasePriority(str, Enum):
    """Enumeration of possible rate case priorities."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class StateCode(str, Enum):
    """US state codes supported by the system."""

    IN = "IN"  # Indiana
    OH = "OH"  # Ohio
    CA = "CA"  # California


class ReviewStatus(str, Enum):
    """Enumeration of possible review statuses."""

    DRAFT = "draft"
    PENDING_REVIEW = "pending_review"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    REQUIRES_REVISION = "requires_revision"


class UserRole(str, Enum):
    """Enumeration of possible user roles."""

    USER = "user"
    ANALYST = "analyst"
    REVIEWER = "reviewer"
    ADMIN = "admin"
    SUPERUSER = "superuser"


class EmailAddress(BaseModel):
    """Value object for email addresses."""

    value: EmailStr = Field(..., description="Email address")

    @property
    def domain(self) -> str:
        """Extract domain from email address."""
        return self.value.split('@')[1]

    def __str__(self) -> str:
        return self.value


class AnalysisProvider(str, Enum):
    """Enumeration of supported AI analysis providers."""

    OPENAI = "openai"
    OLLAMA = "ollama"
    ANTHROPIC = "anthropic"
    MOCK = "mock"


class AnalysisModel(BaseModel):
    """Value object for AI model specifications."""

    provider: AnalysisProvider
    model_name: str
    max_tokens: Optional[int] = None
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)

    def __str__(self) -> str:
        return f"{self.provider.value}/{self.model_name}"


class ConfidenceScore(BaseModel):
    """Value object for confidence scores."""

    value: float = Field(..., ge=0.0, le=1.0, description="Confidence score between 0 and 1")

    @property
    def percentage(self) -> int:
        """Return confidence as percentage."""
        return int(self.value * 100)

    @property
    def level(self) -> str:
        """Return confidence level as string."""
        if self.value >= 0.9:
            return "very_high"
        elif self.value >= 0.8:
            return "high"
        elif self.value >= 0.7:
            return "medium"
        elif self.value >= 0.6:
            return "low"
        else:
            return "very_low"

    def __str__(self) -> str:
        return f"{self.percentage}%"


class Version(BaseModel):
    """Value object for version numbers."""

    major: int = Field(default=1, ge=0)
    minor: int = Field(default=0, ge=0)
    patch: int = Field(default=0, ge=0)

    @validator('major', 'minor', 'patch')
    def validate_version_component(cls, v):
        if v < 0:
            raise ValueError("Version components must be non-negative")
        return v

    def increment_major(self) -> Version:
        """Increment major version."""
        return Version(major=self.major + 1, minor=0, patch=0)

    def increment_minor(self) -> Version:
        """Increment minor version."""
        return Version(major=self.major, minor=self.minor + 1, patch=0)

    def increment_patch(self) -> Version:
        """Increment patch version."""
        return Version(major=self.major, minor=self.minor, patch=self.patch + 1)

    def __str__(self) -> str:
        return f"{self.major}.{self.minor}.{self.patch}"

    def __lt__(self, other: Version) -> bool:
        if not isinstance(other, Version):
            return NotImplemented
        return (self.major, self.minor, self.patch) < (other.major, other.minor, other.patch)

    def __le__(self, other: Version) -> bool:
        if not isinstance(other, Version):
            return NotImplemented
        return (self.major, self.minor, self.patch) <= (other.major, other.minor, other.patch)

    def __gt__(self, other: Version) -> bool:
        if not isinstance(other, Version):
            return NotImplemented
        return (self.major, self.minor, self.patch) > (other.major, other.minor, other.patch)

    def __ge__(self, other: Version) -> bool:
        if not isinstance(other, Version):
            return NotImplemented
        return (self.major, self.minor, self.patch) >= (other.major, other.minor, other.patch)


class AuditAction(str, Enum):
    """Enumeration of audit actions."""

    CREATE = "create"
    READ = "read"
    UPDATE = "update"
    DELETE = "delete"
    LOGIN = "login"
    LOGOUT = "logout"
    EXPORT = "export"
    IMPORT = "import"
    ANALYZE = "analyze"
    REVIEW = "review"
    APPROVE = "approve"
    REJECT = "reject"


class CustomerClass(str, Enum):
    """Enumeration of utility customer classes."""

    RESIDENTIAL = "residential"
    COMMERCIAL = "commercial"
    INDUSTRIAL = "industrial"
    AGRICULTURAL = "agricultural"
    PUBLIC_AUTHORITY = "public_authority"
    TRANSPORTATION = "transportation"
    OTHER = "other"


class RateComponent(str, Enum):
    """Enumeration of rate components."""

    BASE_RATES = "base_rates"
    FUEL_ADJUSTMENT = "fuel_adjustment"
    DEMAND_CHARGES = "demand_charges"
    ENERGY_CHARGES = "energy_charges"
    FIXED_CHARGES = "fixed_charges"
    VARIABLE_CHARGES = "variable_charges"
    RIDERS = "riders"
    SURCHARGES = "surcharges"
    TAXES = "taxes"


class CostAllocationMethod(str, Enum):
    """Enumeration of cost allocation methodologies."""

    EMBEDDED_COST = "embedded_cost"
    MARGINAL_COST = "marginal_cost"
    PEAK_RESPONSIBILITY = "peak_responsibility"
    POLICY_BASED = "policy_based"
    COMPREHENSIVE = "comprehensive"


class RegulatoryBody(str, Enum):
    """Enumeration of state regulatory bodies."""

    IURC = "Indiana Utility Regulatory Commission"
    PUCO = "Public Utilities Commission of Ohio"
    CPUC = "California Public Utilities Commission"


class UtilityType(str, Enum):
    """Enumeration of utility types."""

    ELECTRIC = "electric"
    GAS = "gas"
    WATER = "water"
    WASTEWATER = "wastewater"
    TELECOMMUNICATIONS = "telecommunications"
    COMBINED = "combined"


class AnalysisType(str, Enum):
    """Enumeration of analysis types."""

    COST_OF_SERVICE = "cost_of_service"
    RATE_IMPACT = "rate_impact"
    REGULATORY_COMPLIANCE = "regulatory_compliance"
    MARKET_COMPARISON = "market_comparison"
    POLICY_IMPACT = "policy_impact"
    ENVIRONMENTAL_IMPACT = "environmental_impact"
    MULTI_STATE_COMPARISON = "multi_state_comparison"


class StateSpecificRequirements(BaseModel):
    """Value object for state-specific requirements."""

    state: StateCode
    regulatory_body: RegulatoryBody
    required_elements: List[str] = Field(default_factory=list)
    key_statutes: List[str] = Field(default_factory=list)
    filing_deadlines: Optional[Dict[str, str]] = None
    special_considerations: Optional[List[str]] = None

    @classmethod
    def get_indiana_requirements(cls) -> StateSpecificRequirements:
        """Get Indiana-specific requirements."""
        return cls(
            state=StateCode.IN,
            regulatory_body=RegulatoryBody.IURC,
            required_elements=[
                "test_year_data",
                "cost_of_service_study",
                "rate_design_analysis",
                "customer_impact_study"
            ],
            key_statutes=[
                "IC 8-1-2 (Public Utilities)",
                "IC 8-1-2.5 (Alternative Regulation)"
            ],
            special_considerations=[
                "IURC docket number required",
                "Embedded cost methodology preferred",
                "Focus on ratepayer advocacy"
            ]
        )

    @classmethod
    def get_ohio_requirements(cls) -> StateSpecificRequirements:
        """Get Ohio-specific requirements."""
        return cls(
            state=StateCode.OH,
            regulatory_body=RegulatoryBody.PUCO,
            required_elements=[
                "electric_security_plan",
                "cost_of_service_study",
                "market_rate_comparison",
                "grid_modernization_plan"
            ],
            key_statutes=[
                "ORC Chapter 4901",
                "ORC Chapter 4905",
                "ORC Chapter 4909"
            ],
            special_considerations=[
                "PUCO case number required",
                "Market competition analysis required",
                "Grid modernization considerations"
            ]
        )

    @classmethod
    def get_california_requirements(cls) -> StateSpecificRequirements:
        """Get California-specific requirements."""
        return cls(
            state=StateCode.CA,
            regulatory_body=RegulatoryBody.CPUC,
            required_elements=[
                "general_rate_case",
                "wildfire_mitigation_plan",
                "clean_energy_investments",
                "environmental_impact_assessment"
            ],
            key_statutes=[
                "California Public Utilities Code",
                "Senate Bill 100",
                "Assembly Bill 32"
            ],
            special_considerations=[
                "CPUC proceeding number required",
                "Clean energy compliance required",
                "Wildfire mitigation costs",
                "Environmental impact analysis"
            ]
        )