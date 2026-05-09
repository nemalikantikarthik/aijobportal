"""
Celery Tasks
Background jobs for crawling, matching, and auto-applying
"""

import asyncio
from app.core.celery_app import celery_app
import structlog

logger = structlog.get_logger()


def run_async(coro):
    """Run async coroutine in celery sync context."""
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery_app.task(name="app.tasks.crawl_jobs", bind=True, max_retries=3)
def crawl_jobs(self):
    """Fetch new jobs from all sources."""
    logger.info("Starting job crawl")
    # TODO: initialize crawlers and store results
    return {"status": "completed", "jobs_found": 0}


@celery_app.task(name="app.tasks.parse_resume", bind=True)
def parse_resume(self, resume_id: int, file_path: str):
    """Parse a newly uploaded resume with AI."""
    from app.services.ai.resume_parser import ResumeParserService

    async def _parse():
        parser = ResumeParserService()
        return await parser.parse(file_path)

    result = run_async(_parse())
    logger.info("Resume parsed", resume_id=resume_id, skills=len(result.get("skills", [])))
    return result


@celery_app.task(name="app.tasks.run_auto_apply", bind=True)
def run_auto_apply(self):
    """Check all users and auto-apply to matched jobs."""
    logger.info("Running auto-apply check")
    # TODO: for each user, get matches > threshold, apply
    return {"status": "completed"}


@celery_app.task(name="app.tasks.send_notification", bind=True)
def send_notification(self, user_email: str, notification_type: str, data: dict):
    """Send email notification."""
    from app.utils.email import EmailService

    async def _send():
        svc = EmailService()
        if notification_type == "application_submitted":
            await svc.send_application_confirmation(
                user_email, data["user_name"], data["job_title"], data["company"]
            )

    run_async(_send())


@celery_app.task(name="app.tasks.send_daily_digest")
def send_daily_digest():
    """Send daily digest emails to all active users."""
    logger.info("Sending daily digest emails")
    return {"status": "completed"}
