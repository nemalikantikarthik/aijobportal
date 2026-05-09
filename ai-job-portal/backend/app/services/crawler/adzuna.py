"""
Adzuna Job Crawler - uses Adzuna public API
Requires ADZUNA_APP_ID and ADZUNA_APP_KEY env vars
"""
import json
import structlog
from datetime import datetime, timezone
from app.services.crawler.base_crawler import BaseCrawler, JobData
from app.core.config import settings

logger = structlog.get_logger()

ADZUNA_APP_ID  = getattr(settings, "ADZUNA_APP_ID", "")
ADZUNA_APP_KEY = getattr(settings, "ADZUNA_APP_KEY", "")
BASE_URL = "https://api.adzuna.com/v1/api/jobs/us/search/1"


class AdzunaCrawler(BaseCrawler):
    SOURCE_NAME = "adzuna"
    RATE_LIMIT_DELAY = 3.0

    async def fetch_jobs(self, keywords: list[str], location: str, max_jobs: int) -> list[JobData]:
        if not ADZUNA_APP_ID or not ADZUNA_APP_KEY:
            logger.info("Adzuna credentials not set, skipping")
            return []

        results = []
        for kw in keywords[:3]:
            jobs = await self._fetch(kw, max_jobs // 3)
            results.extend(jobs)
        return results[:max_jobs]

    async def _fetch(self, keyword: str, limit: int) -> list[JobData]:
        params = {
            "app_id":    ADZUNA_APP_ID,
            "app_key":   ADZUNA_APP_KEY,
            "what":      keyword,
            "results_per_page": min(limit, 50),
            "content-type": "application/json",
        }
        html = await self._get(BASE_URL, params=params)
        if not html:
            return []
        try:
            data = json.loads(html)
            raw_jobs = data.get("results", [])
        except Exception:
            return []

        jobs = []
        for raw in raw_jobs:
            try:
                salary_min = int(raw.get("salary_min", 0)) or None
                salary_max = int(raw.get("salary_max", 0)) or None
                job = JobData(
                    external_id=f"adzuna-{raw.get('id','')}",
                    source=self.SOURCE_NAME,
                    source_url=raw.get("redirect_url", ""),
                    title=raw.get("title", ""),
                    company=raw.get("company", {}).get("display_name", ""),
                    location=raw.get("location", {}).get("display_name", ""),
                    salary_min=salary_min,
                    salary_max=salary_max,
                    description=raw.get("description", ""),
                    required_skills=self._extract_skills(raw.get("description", "")),
                    posted_at=self._parse_date(raw.get("created", "")),
                )
                if job.title:
                    jobs.append(job)
            except Exception as e:
                logger.warning("Adzuna parse error", error=str(e))
        return jobs

    def _parse_date(self, s: str):
        try:
            return datetime.fromisoformat(s.replace("Z", "+00:00"))
        except Exception:
            return datetime.now(timezone.utc)
