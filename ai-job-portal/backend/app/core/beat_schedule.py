"""
Celery Beat Schedule
Defines periodic tasks for job crawling, auto-apply, and notifications
"""
from celery.schedules import crontab
from app.core.celery_app import celery_app

celery_app.conf.beat_schedule = {
    # Crawl new jobs every 30 minutes
    "crawl-jobs-every-30-min": {
        "task":     "app.core.tasks.crawl_jobs",
        "schedule": crontab(minute="*/30"),
        "options":  {"queue": "jobs"},
    },

    # Run auto-apply engine every hour
    "auto-apply-every-hour": {
        "task":     "app.core.tasks.run_auto_apply",
        "schedule": crontab(minute=15),     # :15 past each hour
        "options":  {"queue": "applications"},
    },

    # Send daily digest at 8 AM UTC
    "daily-report-8am": {
        "task":     "app.core.tasks.send_daily_report",
        "schedule": crontab(hour=8, minute=0),
        "options":  {"queue": "notifications"},
    },

    # Clean up expired jobs daily at midnight
    "cleanup-expired-jobs": {
        "task":     "app.tasks.cleanup_expired_jobs",
        "schedule": crontab(hour=0, minute=0),
        "options":  {"queue": "jobs"},
    },
}

celery_app.conf.task_routes = {
    "app.core.tasks.crawl_jobs":      {"queue": "jobs"},
    "app.core.tasks.run_auto_apply":  {"queue": "applications"},
    "app.core.tasks.send_daily_report": {"queue": "notifications"},
    "app.tasks.*":                    {"queue": "jobs"},
}
