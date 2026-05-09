"""
Crawler Scheduler - orchestrates all job source crawlers
"""
import asyncio
import structlog
from sqlalchemy import select
from app.core.database import AsyncSessionLocal
from app.models import Job
from app.services.crawler.base_crawler import JobData
from app.core.config import settings

logger = structlog.get_logger()


class CrawlerScheduler:
    """Runs all registered crawlers and saves new jobs to DB."""

    DEFAULT_KEYWORDS = [
        "Software Engineer", "Backend Developer", "Frontend Developer",
        "Full Stack Developer", "Data Engineer", "DevOps Engineer",
        "Machine Learning Engineer", "Product Manager", "Data Scientist",
    ]

    async def run_all(self, keywords: list[str] = None, location: str = "Remote") -> int:
        kw = keywords or self.DEFAULT_KEYWORDS
        all_jobs: list[JobData] = []

        crawlers_to_run = []
        try:
            from app.services.crawler.remotive import RemotiveCrawler
            crawlers_to_run.append(RemotiveCrawler())
        except Exception:
            pass
        try:
            from app.services.crawler.adzuna import AdzunaCrawler
            crawlers_to_run.append(AdzunaCrawler())
        except Exception:
            pass

        for crawler_cls in crawlers_to_run:
            try:
                async with crawler_cls as crawler:
                    jobs = await crawler.fetch_jobs(kw, location, settings.MAX_JOBS_PER_CRAWL)
                    all_jobs.extend(jobs)
                    logger.info("Crawler finished", source=crawler.SOURCE_NAME, count=len(jobs))
            except Exception as e:
                logger.error("Crawler failed", error=str(e))

        saved = await self._save_jobs(all_jobs)
        logger.info("Crawl complete", total=len(all_jobs), saved=saved)
        return saved

    async def _save_jobs(self, jobs: list[JobData]) -> int:
        saved = 0
        async with AsyncSessionLocal() as db:
            for job_data in jobs:
                ext_id = job_data.external_id or job_data.generate_id()
                existing = await db.execute(select(Job).where(Job.external_id == ext_id))
                if existing.scalar_one_or_none():
                    continue

                job = Job(
                    external_id=ext_id,
                    source=job_data.source,
                    source_url=job_data.source_url,
                    title=job_data.title,
                    company=job_data.company,
                    location=job_data.location,
                    work_mode=job_data.work_mode,
                    job_type=job_data.job_type,
                    salary_min=job_data.salary_min,
                    salary_max=job_data.salary_max,
                    description=job_data.description,
                    required_skills=job_data.required_skills,
                    nice_to_have=job_data.nice_to_have,
                    exp_years_min=job_data.exp_years_min,
                    exp_years_max=job_data.exp_years_max,
                    education_required=job_data.education_req,
                    posted_at=job_data.posted_at,
                )
                db.add(job)
                saved += 1
            await db.commit()
        return saved
