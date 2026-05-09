from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, extract
from datetime import datetime, timedelta, timezone

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import User, Application, Job, ApplicationStatus

router = APIRouter()


@router.get("/dashboard")
async def get_dashboard_analytics(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Status breakdown
    status_result = await db.execute(
        select(Application.status, func.count(Application.id))
        .where(Application.user_id == current_user.id)
        .group_by(Application.status)
    )
    status_counts = {row[0]: row[1] for row in status_result.fetchall()}

    # Total applications
    total = sum(status_counts.values())

    # Average match score
    avg_result = await db.execute(
        select(func.avg(Application.match_score))
        .where(Application.user_id == current_user.id)
    )
    avg_score = avg_result.scalar() or 0

    # Applications per day (last 30 days)
    thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
    daily_result = await db.execute(
        select(
            func.date(Application.applied_at).label("date"),
            func.count(Application.id).label("count"),
        )
        .where(
            Application.user_id == current_user.id,
            Application.applied_at >= thirty_days_ago,
        )
        .group_by(func.date(Application.applied_at))
        .order_by(func.date(Application.applied_at))
    )
    daily_data = [{"date": str(row.date), "count": row.count} for row in daily_result.fetchall()]

    # Top companies applied to
    company_result = await db.execute(
        select(Job.company, func.count(Application.id).label("count"))
        .join(Application, Application.job_id == Job.id)
        .where(Application.user_id == current_user.id)
        .group_by(Job.company)
        .order_by(func.count(Application.id).desc())
        .limit(5)
    )
    top_companies = [{"company": row.company, "count": row.count} for row in company_result.fetchall()]

    # Auto vs manual
    auto_result = await db.execute(
        select(Application.is_auto_applied, func.count(Application.id))
        .where(Application.user_id == current_user.id)
        .group_by(Application.is_auto_applied)
    )
    auto_manual = {str(row[0]): row[1] for row in auto_result.fetchall()}

    return {
        "summary": {
            "total_applications": total,
            "avg_match_score": round(avg_score, 1),
            "interview_rate": round(status_counts.get(ApplicationStatus.INTERVIEW, 0) / max(total, 1) * 100, 1),
            "offer_rate": round(status_counts.get(ApplicationStatus.OFFER, 0) / max(total, 1) * 100, 1),
            "auto_applied": auto_manual.get("True", 0),
            "manual_applied": auto_manual.get("False", 0),
        },
        "status_breakdown": status_counts,
        "daily_applications": daily_data,
        "top_companies": top_companies,
    }


@router.get("/skill-gaps")
async def get_skill_gaps(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Analyze skill gaps based on applied/matched jobs."""
    # Get all jobs the user applied to
    result = await db.execute(
        select(Job)
        .join(Application, Application.job_id == Job.id)
        .where(Application.user_id == current_user.id)
    )
    jobs = result.scalars().all()

    # Aggregate required skills
    from collections import Counter
    skill_counter = Counter()
    for job in jobs:
        for skill in (job.required_skills or []):
            skill_counter[skill.lower()] += 1

    # User skills
    user_skills = set()
    for resume in current_user.resumes:
        user_skills.update([s.lower() for s in (resume.skills or [])])

    gaps = [
        {"skill": skill, "demand": count}
        for skill, count in skill_counter.most_common(20)
        if skill not in user_skills
    ]

    return {"skill_gaps": gaps, "user_skills": list(user_skills)}
