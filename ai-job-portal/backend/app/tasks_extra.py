"""
Extra Celery Tasks - cleanup and utilities
Imported by the celery worker alongside app/tasks.py
"""
import asyncio
import structlog
from datetime import datetime, timedelta, timezone
from app.core.celery_app import celery_app

logger = structlog.get_logger()


def run_async(coro):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery_app.task(name="app.tasks.cleanup_expired_jobs")
def cleanup_expired_jobs():
    """Mark jobs older than 60 days as inactive."""
    async def _cleanup():
        from sqlalchemy import update
        from app.core.database import AsyncSessionLocal
        from app.models.job import Job
        cutoff = datetime.now(timezone.utc) - timedelta(days=60)
        async with AsyncSessionLocal() as db:
            await db.execute(
                update(Job)
                .where(Job.crawled_at < cutoff, Job.is_active == True)
                .values(is_active=False)
            )
            await db.commit()
    run_async(_cleanup())
    return {"status": "done"}


@celery_app.task(name="app.tasks.generate_cover_letter", bind=True)
def generate_cover_letter(self, application_id: int):
    """Generate AI cover letter for an application."""
    async def _generate():
        from sqlalchemy import select
        from sqlalchemy.orm import selectinload
        from app.core.database import AsyncSessionLocal
        from app.models.application import Application
        from app.services.ai.cover_letter import CoverLetterService
        async with AsyncSessionLocal() as db:
            res = await db.execute(
                select(Application)
                .options(
                    selectinload(Application.user),
                    selectinload(Application.job),
                    selectinload(Application.resume),
                )
                .where(Application.id == application_id)
            )
            app = res.scalar_one_or_none()
            if not app:
                return
            svc = CoverLetterService()
            cl = await svc.generate(
                user_name=app.user.full_name,
                user_skills=app.resume.skills if app.resume else [],
                user_experience=app.resume.experience if app.resume else [],
                job_title=app.job.title,
                company_name=app.job.company,
                job_description=app.job.description or "",
                match_score=app.match_score,
                missing_skills=app.missing_skills or [],
            )
            app.cover_letter = cl
            await db.commit()
    run_async(_generate())
    return {"status": "done", "application_id": application_id}
