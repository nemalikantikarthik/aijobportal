"""
Job SQLAlchemy Model
"""
from sqlalchemy import (
    Column, Integer, String, Boolean, Text,
    DateTime, JSON, Enum as SAEnum
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.core.database import Base


class WorkMode(str, enum.Enum):
    REMOTE  = "remote"
    ONSITE  = "onsite"
    HYBRID  = "hybrid"


class JobType(str, enum.Enum):
    FULL_TIME  = "full_time"
    PART_TIME  = "part_time"
    CONTRACT   = "contract"
    FREELANCE  = "freelance"
    INTERNSHIP = "internship"


class Job(Base):
    __tablename__ = "jobs"

    id          = Column(Integer, primary_key=True, index=True)
    external_id = Column(String(255), unique=True, index=True)
    source      = Column(String(100), nullable=False)
    source_url  = Column(String(1000), nullable=False)

    title           = Column(String(500), nullable=False)
    company         = Column(String(255), nullable=False)
    location        = Column(String(255), nullable=True)
    work_mode       = Column(SAEnum(WorkMode), nullable=True)
    job_type        = Column(SAEnum(JobType), nullable=True)
    salary_min      = Column(Integer, nullable=True)
    salary_max      = Column(Integer, nullable=True)
    salary_currency = Column(String(10), default="USD")

    description     = Column(Text, nullable=False, default="")
    requirements    = Column(JSON, default=list)
    required_skills = Column(JSON, default=list)
    nice_to_have    = Column(JSON, default=list)

    experience_years_min  = Column(Integer, nullable=True)
    experience_years_max  = Column(Integer, nullable=True)
    education_required    = Column(String(100), nullable=True)

    is_active  = Column(Boolean, default=True)
    posted_at  = Column(DateTime(timezone=True), nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    crawled_at = Column(DateTime(timezone=True), server_default=func.now())

    applications = relationship("Application", back_populates="job")
