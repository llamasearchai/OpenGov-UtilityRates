"""SQLAlchemy database models for OpenRates."""

from datetime import datetime
from typing import Optional
from uuid import uuid4

from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class RateCaseModel(Base):
    """SQLAlchemy model for RateCase."""

    __tablename__ = "rate_cases"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    case_number = Column(String(50), nullable=True)
    utility_name = Column(String(255), nullable=False)
    filing_date = Column(DateTime, nullable=True)
    status = Column(String(50), nullable=False, default="draft")
    priority = Column(String(50), nullable=False, default="medium")
    state = Column(String(2), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Relationships
    cost_studies = relationship("CostStudyModel", back_populates="rate_case", cascade="all, delete-orphan")
    analyses = relationship("AnalysisModel", back_populates="rate_case", cascade="all, delete-orphan")


class CostStudyModel(Base):
    """SQLAlchemy model for CostStudy."""

    __tablename__ = "cost_studies"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    methodology = Column(Text, nullable=False)
    rate_case_id = Column(UUID(as_uuid=True), ForeignKey("rate_cases.id"), nullable=True)
    author = Column(String(255), nullable=False)
    review_status = Column(String(50), nullable=False, default="draft")
    version = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Relationships
    rate_case = relationship("RateCaseModel", back_populates="cost_studies")
    analyses = relationship("AnalysisModel", back_populates="cost_study", cascade="all, delete-orphan")


class AnalysisModel(Base):
    """SQLAlchemy model for Analysis."""

    __tablename__ = "analyses"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    prompt = Column(Text, nullable=False)
    result = Column(Text, nullable=False)
    provider = Column(String(50), nullable=False)
    model = Column(String(100), nullable=False)
    confidence_score = Column(Float, nullable=True)
    analysis_metadata = Column(Text, nullable=False, default="{}")  # JSON as text
    rate_case_id = Column(UUID(as_uuid=True), ForeignKey("rate_cases.id"), nullable=True)
    cost_study_id = Column(UUID(as_uuid=True), ForeignKey("cost_studies.id"), nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Relationships
    rate_case = relationship("RateCaseModel", back_populates="analyses")
    cost_study = relationship("CostStudyModel", back_populates="analyses")


class UserModel(Base):
    """SQLAlchemy model for User."""

    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    email = Column(String(255), nullable=False, unique=True, index=True)
    username = Column(String(50), nullable=False, unique=True, index=True)
    full_name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)
    is_superuser = Column(Boolean, nullable=False, default=False)
    role = Column(String(50), nullable=False, default="user")
    last_login = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class AuditLogModel(Base):
    """SQLAlchemy model for AuditLog."""

    __tablename__ = "audit_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    action = Column(String(50), nullable=False)
    resource_type = Column(String(50), nullable=False)
    resource_id = Column(UUID(as_uuid=True), nullable=True)
    details = Column(Text, nullable=False, default="{}")  # JSON as text
    ip_address = Column(String(45), nullable=True)  # IPv6 support
    user_agent = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Relationships
    user = relationship("UserModel")