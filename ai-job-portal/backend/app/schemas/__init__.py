"""
Pydantic Schemas - request/response validation for all models
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Any
from datetime import datetime
from enum import Enum


# ── Enums ────────────────────────────────────────────────────────────────────

class WorkModeEnum(str, Enum):
    REMOTE  = "remote"
    ONSITE  = "onsite"
    HYBRID  = "hybrid"


class JobTypeEnum(str, Enum):
    FULL_TIME  = "full_time"
    PART_TIME  = "part_time"
    CONTRACT   = "contract"
    FREELANCE  = "freelance"
    INTERNSHIP = "internship"


class AppStatusEnum(str, Enum):
    PENDING      = "pending"
    APPLIED      = "applied"
    UNDER_REVIEW = "under_review"
    INTERVIEW    = "interview"
    REJECTED     = "rejected"
    OFFER        = "offer"
    WITHDRAWN    = "withdrawn"


# ── Auth Schemas ──────────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    email:     EmailStr
    password:  str = Field(min_length=8)
    full_name: str = Field(min_length=1, max_length=255)


class LoginResponse(BaseModel):
    access_token:  str
    refresh_token: str
    token_type:    str = "bearer"
    user_id:       int
    full_name:     str
    email:         str


# ── User Schemas ──────────────────────────────────────────────────────────────

class UserProfileResponse(BaseModel):
    id:                   int
    email:                str
    full_name:            str
    phone:                Optional[str]
    location:             Optional[str]
    linkedin_url:         Optional[str]
    github_url:           Optional[str]
    portfolio_url:        Optional[str]
    desired_roles:        List[str] = []
    preferred_locations:  List[str] = []
    preferred_work_mode:  Optional[str]
    salary_min:           Optional[int]
    salary_max:           Optional[int]
    preferred_job_types:  List[str] = []
    auto_apply_enabled:   bool
    auto_apply_threshold: int
    approval_threshold:   int
    daily_apply_limit:    int
    created_at:           Optional[datetime]

    class Config:
        from_attributes = True


class UpdateProfileRequest(BaseModel):
    full_name:            Optional[str] = None
    phone:                Optional[str] = None
    location:             Optional[str] = None
    linkedin_url:         Optional[str] = None
    github_url:           Optional[str] = None
    portfolio_url:        Optional[str] = None
    desired_roles:        Optional[List[str]] = None
    preferred_locations:  Optional[List[str]] = None
    preferred_work_mode:  Optional[str] = None
    salary_min:           Optional[int] = None
    salary_max:           Optional[int] = None
    preferred_job_types:  Optional[List[str]] = None
    auto_apply_enabled:   Optional[bool] = None
    auto_apply_threshold: Optional[int] = Field(None, ge=50, le=100)
    approval_threshold:   Optional[int] = Field(None, ge=30, le=95)
    daily_apply_limit:    Optional[int] = Field(None, ge=1, le=100)


# ── Resume Schemas ────────────────────────────────────────────────────────────

class ResumeResponse(BaseModel):
    id:             int
    filename:       str
    file_url:       str
    is_primary:     bool
    ats_score:      Optional[float]
    ats_feedback:   List[str] = []
    skills:         List[str] = []
    experience:     List[Any] = []
    education:      List[Any] = []
    certifications: List[Any] = []
    created_at:     Optional[datetime]

    class Config:
        from_attributes = True


# ── Job Schemas ───────────────────────────────────────────────────────────────

class JobResponse(BaseModel):
    id:              int
    title:           str
    company:         str
    location:        Optional[str]
    work_mode:       Optional[str]
    job_type:        Optional[str]
    salary_min:      Optional[int]
    salary_max:      Optional[int]
    required_skills: List[str] = []
    source:          str
    source_url:      str
    posted_at:       Optional[datetime]

    class Config:
        from_attributes = True


class JobDetailResponse(JobResponse):
    description:         str
    requirements:        List[str] = []
    nice_to_have:        List[str] = []
    experience_years_min: Optional[int]
    experience_years_max: Optional[int]
    education_required:   Optional[str]


class MatchedJobResponse(BaseModel):
    id:              int
    title:           str
    company:         str
    location:        Optional[str]
    work_mode:       Optional[str]
    match_score:     float
    required_skills: List[str] = []
    source_url:      str


# ── Application Schemas ───────────────────────────────────────────────────────

class ApplicationResponse(BaseModel):
    id:              int
    job:             dict
    match_score:     float
    match_breakdown: Optional[dict]
    missing_skills:  List[str] = []
    status:          str
    applied_at:      Optional[datetime]
    is_auto_applied: bool
    cover_letter:    Optional[str]
    notes:           Optional[str]
    interview_date:  Optional[datetime]
    created_at:      Optional[datetime]

    class Config:
        from_attributes = True


class UpdateStatusRequest(BaseModel):
    status:         AppStatusEnum
    notes:          Optional[str] = None
    interview_date: Optional[datetime] = None


class ApplyRequest(BaseModel):
    job_id: int


# ── Analytics Schemas ─────────────────────────────────────────────────────────

class DashboardSummary(BaseModel):
    total_applications: int
    avg_match_score:    float
    interview_rate:     float
    offer_rate:         float
    auto_applied:       int
    manual_applied:     int


class SkillGap(BaseModel):
    skill:  str
    demand: int


class DailyCount(BaseModel):
    date:  str
    count: int
