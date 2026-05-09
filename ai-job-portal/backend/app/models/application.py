"""
Application SQLAlchemy Model
"""
from sqlalchemy import (
    Column, Integer, Float, Text, Boolean,
    DateTime, ForeignKey, JSON, Enum as SAEnum
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.core.database import Base


class ApplicationStatus(str, enum.Enum):
    PENDING      = "pending"
    APPLIED      = "applied"
    UNDER_REVIEW = "under_review"
    INTERVIEW    = "interview"
    REJECTED     = "rejected"
    OFFER        = "offer"
    WITHDRAWN    = "withdrawn"


class Application(Base):
    __tablename__ = "applications"

    id        = Column(Integer, primary_key=True, index=True)
    user_id   = Column(Integer, ForeignKey("users.id",   ondelete="CASCADE"), nullable=False)
    job_id    = Column(Integer, ForeignKey("jobs.id",    ondelete="CASCADE"), nullable=False)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True)

    match_score     = Column(Float,  nullable=False, default=0.0)
    match_breakdown = Column(JSON,   default=dict)
    missing_skills  = Column(JSON,   default=list)

    cover_letter    = Column(Text,   nullable=True)
    status          = Column(SAEnum(ApplicationStatus), default=ApplicationStatus.PENDING)
    applied_at      = Column(DateTime(timezone=True), nullable=True)
    is_auto_applied = Column(Boolean, default=False)

    notes          = Column(Text,    nullable=True)
    interview_date = Column(DateTime(timezone=True), nullable=True)
    offer_amount   = Column(Integer, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user   = relationship("User",   back_populates="applications")
    job    = relationship("Job",    back_populates="applications")
    resume = relationship("Resume", back_populates="applications")
