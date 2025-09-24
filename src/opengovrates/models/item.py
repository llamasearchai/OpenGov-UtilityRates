"""Data models for OpenRates."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, validator


class ItemCreate(BaseModel):
    """Model for creating new Item."""

    name: str = Field(..., description="Item name")
    description: str = Field(..., description="Item description")


class Item(ItemCreate):
    """Complete Item model."""

    id: str = Field(..., description="Unique database identifier")
    created_at: str = Field(..., description="Creation timestamp")
    updated_at: str = Field(..., description="Last update timestamp")

    class Config:
        from_attributes = True


class RateCaseBase(BaseModel):
    """Base model for RateCase."""

    name: str = Field(..., description="RateCase name")
    description: str = Field(..., description="RateCase description")


class RateCaseCreate(RateCaseBase):
    """Model for creating new RateCase."""


class RateCase(RateCaseBase):
    """Complete RateCase model."""

    id: UUID = Field(default_factory=uuid4, description="Unique database identifier")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")

    class Config:
        from_attributes = True


class CostStudyBase(BaseModel):
    """Base model for CostStudy."""

    title: str = Field(..., description="CostStudy title")
    content: str = Field(..., description="CostStudy content")


class CostStudyCreate(CostStudyBase):
    """Model for creating new CostStudy."""


class CostStudy(CostStudyBase):
    """Complete CostStudy model."""

    id: UUID = Field(default_factory=uuid4, description="Unique database identifier")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")

    class Config:
        from_attributes = True