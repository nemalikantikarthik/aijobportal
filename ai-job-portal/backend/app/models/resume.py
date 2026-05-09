"""
Resume SQLAlchemy Model
"""
from sqlalchemy import (
    Column, Integer, String, Boolean, Float, Text,
    DateTime, ForeignKey, JSON
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class Resume(Base):
    __tablename__ = "resumes"

    id             = Column(Integer, primary_key=True, index=True)
    user_id        = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    filename       = Column(String(255), nullable=False)
    file_url       = Column(String(1000), nullable=False)
    file_size      = Column(Integer, nullable=True)

    # AI-parsed content
    raw_text       = Column(Text, nullable=True)
    parsed_data    = Column(JSON, default=dict)
    skills         = Column(JSON, default=list)
    experience     = Column(JSON, default=list)
    education      = Column(JSON, default=list)
    certifications = Column(JSON, default=list)
    languages      = Column(JSON, default=list)

    # ATS analysis
    ats_score      = Column(Float, nullable=True)
    ats_feedback   = Column(JSON, default=list)

    is_primary = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user         = relationship("User",        back_populates="resumes")
    applications = relationship("Application", back_populates="resume")
