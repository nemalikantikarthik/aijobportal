from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime, timezone
from typing import Optional
from pydantic import BaseModel

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import User, Job, Application, Resume, ApplicationStatus

router = APIRouter()


class UpdateStatusRequest(BaseModel):
    status: ApplicationStatus
    notes: Optional[str] = None
    interview_date: Optional[datetime] = None


@router.get("/")
async def list_applications(
    status: Optional[ApplicationStatus] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(Application, Job).join(Job).where(Application.user_id == current_user.id)
    if status:
        query = query.where(Application.status == status)
    query = query.order_by(Application.created_at.desc())

    result = await db.execute(query)
    rows = result.all()

    return {
        "applications": [
            {
                "id": app.id,
                "job": {
                    "id": job.id,
                    "title": job.title,
                    "company": job.company,
                    "location": job.location,
                    "source_url": job.source_url,
                },
                "match_score": app.match_score,
                "status": app.status,
                "applied_at": app.applied_at,
                "is_auto_applied": app.is_auto_applied,
                "notes": app.notes,
                "interview_date": app.interview_date,
            }
            for app, job in rows
        ]
    }


@router.post("/apply/{job_id}")
async def apply_to_job(
    job_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Manually trigger application to a specific job."""
    # Check job exists
    job_result = await db.execute(select(Job).where(Job.id == job_id))
    job = job_result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    # Check duplicate
    dup = await db.execute(
        select(Application).where(
            Application.user_id == current_user.id,
            Application.job_id == job_id,
        )
    )
    if dup.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Already applied to this job")

    # Get primary resume
    resume_result = await db.execute(
        select(Resume).where(
            Resume.user_id == current_user.id,
            Resume.is_primary == True,
        )
    )
    resume = resume_result.scalar_one_or_none()

    # Calculate basic match score
    user_skills = set()
    if resume:
        user_skills = {s.lower() for s in (resume.skills or [])}
    required = {s.lower() for s in (job.required_skills or [])}
    score = round((len(user_skills & required) / max(len(required), 1)) * 100, 1)

    application = Application(
        user_id=current_user.id,
        job_id=job_id,
        resume_id=resume.id if resume else None,
        match_score=score,
        status=ApplicationStatus.APPLIED,
        applied_at=datetime.now(timezone.utc),
        is_auto_applied=False,
    )
    db.add(application)
    await db.flush()

    return {
        "message": "Application submitted successfully",
        "application_id": application.id,
        "match_score": score,
        "status": "applied",
    }


@router.patch("/{application_id}/status")
async def update_application_status(
    application_id: int,
    payload: UpdateStatusRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Application).where(
            Application.id == application_id,
            Application.user_id == current_user.id,
        )
    )
    app = result.scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")

    app.status = payload.status
    if payload.notes:
        app.notes = payload.notes
    if payload.interview_date:
        app.interview_date = payload.interview_date

    return {"message": "Status updated", "status": app.status}


@router.get("/stats")
async def get_application_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Application.status, func.count(Application.id))
        .where(Application.user_id == current_user.id)
        .group_by(Application.status)
    )
    status_counts = {row[0]: row[1] for row in result.fetchall()}

    avg_result = await db.execute(
        select(func.avg(Application.match_score)).where(
            Application.user_id == current_user.id
        )
    )
    avg_score = avg_result.scalar() or 0

    return {
        "total": sum(status_counts.values()),
        "by_status": status_counts,
        "avg_match_score": round(avg_score, 1),
        "interview_rate": round(
            status_counts.get("interview", 0)
            / max(sum(status_counts.values()), 1)
            * 100,
            1,
        ),
    }
