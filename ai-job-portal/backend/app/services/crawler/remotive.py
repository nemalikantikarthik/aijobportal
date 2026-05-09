"""
Remotive.com Crawler - fetches remote tech jobs via public API
"""
import aiohttp
import structlog
from datetime import datetime, timezone
from app.services.crawler.base_crawler import BaseCrawler, JobData

logger = structlog.get_logger()


class RemotiveCrawler(BaseCrawler):
    SOURCE_NAME = "remotive"
    API_URL = "https://remotive.com/api/remote-jobs"

    async def fetch_jobs(self, keywords: list[str], location: str, max_jobs: int) -> list[JobData]:
        results = []
        for kw in keywords[:5]:  # limit API calls
            jobs = await self._fetch_for_keyword(kw, max_jobs // 5)
            results.extend(jobs)
            if len(results) >= max_jobs:
                break
        return results[:max_jobs]

    async def _fetch_for_keyword(self, keyword: str, limit: int) -> list[JobData]:
        html = await self._get(self.API_URL, params={"search": keyword, "limit": limit})
        if not html:
            return []
        import json
        try:
            data = json.loads(html)
            jobs_raw = data.get("jobs", [])
        except Exception:
            return []

        jobs = []
        for raw in jobs_raw:
            try:
                salary_min, salary_max = self._parse_salary(raw.get("salary", "") or "")
                job = JobData(
                    external_id=f"remotive-{raw.get('id', '')}",
                    source=self.SOURCE_NAME,
                    source_url=raw.get("url", ""),
                    title=raw.get("title", ""),
                    company=raw.get("company_name", ""),
                    location=raw.get("candidate_required_location", "Remote"),
                    work_mode="remote",
                    job_type=self._map_job_type(raw.get("job_type", "")),
                    salary_min=salary_min,
                    salary_max=salary_max,
                    description=raw.get("description", ""),
                    required_skills=self._extract_skills(raw.get("description", "")),
                    posted_at=self._parse_date(raw.get("publication_date", "")),
                )
                if not job.external_id or not job.title:
                    continue
                jobs.append(job)
            except Exception as e:
                logger.warning("Failed to parse remotive job", error=str(e))
        return jobs

    def _map_job_type(self, raw: str) -> str:
        mapping = {
            "full_time": "full_time",
            "part_time": "part_time",
            "contract": "contract",
            "freelance": "freelance",
            "internship": "internship",
        }
        return mapping.get(raw.lower().replace(" ", "_"), "full_time")

    def _parse_date(self, date_str: str):
        try:
            return datetime.strptime(date_str[:10], "%Y-%m-%d").replace(tzinfo=timezone.utc)
        except Exception:
            return datetime.now(timezone.utc)
