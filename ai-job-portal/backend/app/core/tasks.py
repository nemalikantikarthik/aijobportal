"""
Background Celery Tasks
"""
import asyncio
from datetime import datetime, timezone
from app.core.celery_app import celery_app


def run_async(coro):
    """Helper to run async functions in Celery sync tasks."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery_app.task(name="app.core.tasks.crawl_jobs", bind=True, max_retries=3)
def crawl_jobs(self):
    """Crawl jobs from all configured sources."""
    async def _crawl():
        from app.services.crawler.scheduler import CrawlerScheduler
        scheduler = CrawlerScheduler()
        return await scheduler.run_all()

    try:
        result = run_async(_crawl())
        return {"status": "success", "jobs_found": result}
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)


@celery_app.task(name="app.core.tasks.run_auto_apply", bind=True, max_retries=2)
def run_auto_apply(self):
    """
    For each active user with auto-apply enabled:
    1. Find unprocessed high-match jobs
    2. Auto-apply if score >= threshold
    3. Queue for approval if score is in approval range
    """
    async def _auto_apply():
        from sqlalchemy import select
        from app.core.database import AsyncSessionLocal
        from app.models import User, Job, Application, Resume, ApplicationStatus
        from app.services.ai.job_matcher import JobMatcherService
        from app.utils.email import EmailService

        matcher = EmailService()
        job_matcher = JobMatcherService()
        applied_count = 0

        async with AsyncSessionLocal() as db:
            # Get all active auto-apply users
            users_result = await db.execute(
                select(User).where(User.is_active == True, User.auto_apply_enabled == True)
            )
            users = users_result.scalars().all()

            for user in users:
                # Get primary resume
                resume_result = await db.execute(
                    select(Resume).where(Resume.user_id == user.id, Resume.is_primary == True)
                )
                resume = resume_result.scalar_one_or_none()
                if not resume or not resume.skills:
                    continue

                # Get already-applied job IDs
                applied_result = await db.execute(
                    select(Application.job_id).where(Application.user_id == user.id)
                )
                applied_ids = {r[0] for r in applied_result.fetchall()}

                # Get candidate jobs
                jobs_result = await db.execute(
                    select(Job)
                    .where(Job.is_active == True, ~Job.id.in_(applied_ids))
                    .limit(50)
                )
                jobs = jobs_result.scalars().all()

                for job in jobs:
                    match_result = job_matcher.calculate_match_score(
                        user_skills=resume.skills or [],
                        user_experience_years=sum(
                            e.get("years", 0) for e in (resume.experience or [])
                        ),
                        user_education=resume.education or [],
                        user_location=user.location,
                        user_salary_min=user.salary_min,
                        user_salary_max=user.salary_max,
                        job={
                            "required_skills": job.required_skills,
                            "nice_to_have": job.nice_to_have,
                            "experience_years_min": job.experience_years_min,
                            "experience_years_max": job.experience_years_max,
                            "education_required": job.education_required,
                            "location": job.location,
                            "work_mode": str(job.work_mode) if job.work_mode else None,
                            "salary_min": job.salary_min,
                            "salary_max": job.salary_max,
                        },
                    )
                    score = match_result["total_score"]

                    if score >= user.auto_apply_threshold:
                        status = ApplicationStatus.APPLIED
                        is_auto = True
                        applied_at = datetime.now(timezone.utc)
                    elif score >= user.approval_threshold:
                        status = ApplicationStatus.PENDING
                        is_auto = False
                        applied_at = None
                    else:
                        continue

                    application = Application(
                        user_id=user.id,
                        job_id=job.id,
                        resume_id=resume.id,
                        match_score=score,
                        match_breakdown=match_result["breakdown"],
                        missing_skills=match_result["missing_skills"],
                        status=status,
                        applied_at=applied_at,
                        is_auto_applied=is_auto,
                    )
                    db.add(application)
                    applied_count += 1

            await db.commit()
        return applied_count

    try:
        count = run_async(_auto_apply())
        return {"status": "success", "applications_created": count}
    except Exception as exc:
        raise self.retry(exc=exc, countdown=120)


@celery_app.task(name="app.core.tasks.send_daily_report")
def send_daily_report():
    """Send daily application report to all users."""
    async def _send():
        from sqlalchemy import select, func
        from app.core.database import AsyncSessionLocal
        from app.models import User, Application
        from app.utils.email import EmailService

        email_svc = EmailService()
        async with AsyncSessionLocal() as db:
            users_result = await db.execute(
                select(User).where(User.is_active == True)
            )
            users = users_result.scalars().all()
            for user in users:
                count_result = await db.execute(
                    select(func.count(Application.id)).where(
                        Application.user_id == user.id,
                        Application.status == "applied",
                    )
                )
                total = count_result.scalar() or 0
                await email_svc.send_daily_summary(user.email, user.full_name, total)

    run_async(_send())
    return {"status": "sent"}


@celery_app.task(name="app.core.tasks.parse_resume_task")
def parse_resume_task(resume_id: int, file_path: str):
    """Parse a resume in the background."""
    async def _parse():
        from sqlalchemy import select
        from app.core.database import AsyncSessionLocal
        from app.models import Resume
        from app.services.ai.resume_parser import ResumeParserService

        async with AsyncSessionLocal() as db:
            result = await db.execute(select(Resume).where(Resume.id == resume_id))
            resume = result.scalar_one_or_none()
            if not resume:
                return

            parser = ResumeParserService()
            parsed = await parser.parse(file_path)
            resume.raw_text = parsed.get("raw_text", "")
            resume.parsed_data = parsed
            resume.skills = parsed.get("skills", [])
            resume.experience = parsed.get("experience", [])
            resume.education = parsed.get("education", [])
            resume.certifications = parsed.get("certifications", [])
            resume.ats_score = parsed.get("ats_score", 0)
            resume.ats_feedback = parsed.get("ats_feedback", [])
            await db.commit()

    run_async(_parse())
