from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional, List

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import User

router = APIRouter()


class UpdateProfileRequest(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    desired_roles: Optional[List[str]] = None
    preferred_locations: Optional[List[str]] = None
    preferred_work_mode: Optional[str] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    preferred_job_types: Optional[List[str]] = None
    auto_apply_enabled: Optional[bool] = None
    auto_apply_threshold: Optional[int] = None
    approval_threshold: Optional[int] = None
    daily_apply_limit: Optional[int] = None


@router.get("/me")
async def get_profile(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "phone": current_user.phone,
        "location": current_user.location,
        "linkedin_url": current_user.linkedin_url,
        "github_url": current_user.github_url,
        "portfolio_url": current_user.portfolio_url,
        "desired_roles": current_user.desired_roles or [],
        "preferred_locations": current_user.preferred_locations or [],
        "preferred_work_mode": current_user.preferred_work_mode,
        "salary_min": current_user.salary_min,
        "salary_max": current_user.salary_max,
        "preferred_job_types": current_user.preferred_job_types or [],
        "auto_apply_enabled": current_user.auto_apply_enabled,
        "auto_apply_threshold": current_user.auto_apply_threshold,
        "approval_threshold": current_user.approval_threshold,
        "daily_apply_limit": current_user.daily_apply_limit,
        "created_at": current_user.created_at,
    }


@router.put("/me")
async def update_profile(
    payload: UpdateProfileRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(current_user, field, value)
    await db.flush()
    return {"message": "Profile updated successfully"}


@router.delete("/me")
async def delete_account(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    current_user.is_active = False
    await db.flush()
    return {"message": "Account deactivated"}
