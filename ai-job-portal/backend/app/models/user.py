"""
User SQLAlchemy Model
Standalone import-safe model file
"""
from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime, JSON, Enum as SAEnum
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.core.database import Base


class WorkMode(str, enum.Enum):
    REMOTE  = "remote"
    ONSITE  = "onsite"
    HYBRID  = "hybrid"


class User(Base):
    __tablename__ = "users"

    id               = Column(Integer, primary_key=True, index=True)
    email            = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password  = Column(String(255), nullable=True)
    full_name        = Column(String(255), nullable=False)
    phone            = Column(String(30), nullable=True)
    location         = Column(String(255), nullable=True)
    linkedin_url     = Column(String(500), nullable=True)
    github_url       = Column(String(500), nullable=True)
    portfolio_url    = Column(String(500), nullable=True)

    # OAuth
    google_id        = Column(String(255), unique=True, nullable=True)
    linkedin_id      = Column(String(255), unique=True, nullable=True)

    # Job Preferences
    desired_roles         = Column(JSON, default=list)
    preferred_locations   = Column(JSON, default=list)
    preferred_work_mode   = Column(SAEnum(WorkMode), default=WorkMode.REMOTE)
    salary_min            = Column(Integer, nullable=True)
    salary_max            = Column(Integer, nullable=True)
    preferred_job_types   = Column(JSON, default=list)

    # Auto-apply settings
    auto_apply_enabled    = Column(Boolean, default=True)
    auto_apply_threshold  = Column(Integer, default=85)
    approval_threshold    = Column(Integer, default=70)
    daily_apply_limit     = Column(Integer, default=20)

    is_active  = Column(Boolean, default=True)
    is_admin   = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    resumes      = relationship("Resume",      back_populates="user", cascade="all, delete-orphan")
    applications = relationship("Application", back_populates="user", cascade="all, delete-orphan")
