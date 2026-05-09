from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import User, Job, Application

router = APIRouter()


@router.get("/")
async def list_jobs(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    location: Optional[str] = None,
    work_mode: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all available jobs with optional filters."""
    query = select(Job).where(Job.is_active == True)

    if search:
        query = query.where(
            Job.title.ilike(f"%{search}%") | Job.company.ilike(f"%{search}%")
        )
    if location:
        query = query.where(Job.location.ilike(f"%{location}%"))
    if work_mode:
        query = query.where(Job.work_mode == work_mode)

    total_result = await db.execute(select(func.count()).select_from(query.subquery()))
    total = total_result.scalar()

    query = query.offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(query)
    jobs = result.scalars().all()

    return {
        "total": total,
        "page": page,
        "per_page": per_page,
        "jobs": [
            {
                "id": j.id,
                "title": j.title,
                "company": j.company,
                "location": j.location,
                "work_mode": j.work_mode,
                "job_type": j.job_type,
                "salary_min": j.salary_min,
                "salary_max": j.salary_max,
                "required_skills": j.required_skills,
                "source": j.source,
                "source_url": j.source_url,
                "posted_at": j.posted_at,
            }
            for j in jobs
        ],
    }


@router.get("/matches")
async def get_matched_jobs(
    limit: int = Query(20, le=50),
    min_score: float = Query(0.0, ge=0, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get AI-matched jobs for the current user."""
    # Get already-applied job IDs
    applied = await db.execute(
        select(Application.job_id).where(Application.user_id == current_user.id)
    )
    applied_ids = {row[0] for row in applied.fetchall()}

    # Fetch active jobs not yet applied
    result = await db.execute(
        select(Job).where(Job.is_active == True, ~Job.id.in_(applied_ids)).limit(200)
    )
    jobs = result.scalars().all()

    # Score each job (simplified inline — in production use JobMatcherService)
    user_skills = set()
    for resume in current_user.resumes:
        user_skills.update([s.lower() for s in (resume.skills or [])])

    scored_jobs = []
    for job in jobs:
        required = set([s.lower() for s in (job.required_skills or [])])
        if not required:
            score = 60.0
        else:
            matched = user_skills & required
            score = round((len(matched) / len(required)) * 100, 1)

        if score >= min_score:
            scored_jobs.append({"job": job, "score": score})

    scored_jobs.sort(key=lambda x: x["score"], reverse=True)
    scored_jobs = scored_jobs[:limit]

    return {
        "matches": [
            {
                "id": item["job"].id,
                "title": item["job"].title,
                "company": item["job"].company,
                "location": item["job"].location,
                "work_mode": item["job"].work_mode,
                "match_score": item["score"],
                "required_skills": item["job"].required_skills,
                "source_url": item["job"].source_url,
            }
            for item in scored_jobs
        ]
    }


@router.get("/{job_id}")
async def get_job(
    job_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a single job by ID."""
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    if not job:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Job not found")

    return {
        "id": job.id,
        "title": job.title,
        "company": job.company,
        "location": job.location,
        "work_mode": job.work_mode,
        "job_type": job.job_type,
        "description": job.description,
        "required_skills": job.required_skills,
        "salary_min": job.salary_min,
        "salary_max": job.salary_max,
        "source": job.source,
        "source_url": job.source_url,
        "posted_at": job.posted_at,
    }
