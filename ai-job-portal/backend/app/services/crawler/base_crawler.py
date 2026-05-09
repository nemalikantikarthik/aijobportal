"""
Base Job Crawler
Abstract base class for all job source crawlers
"""

import hashlib
import asyncio
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Optional
import structlog
import aiohttp
from bs4 import BeautifulSoup

logger = structlog.get_logger()


class JobData:
    """Normalized job data structure returned by all crawlers."""
    def __init__(self, **kwargs):
        self.external_id:     str           = kwargs.get("external_id", "")
        self.source:          str           = kwargs.get("source", "")
        self.source_url:      str           = kwargs.get("source_url", "")
        self.title:           str           = kwargs.get("title", "")
        self.company:         str           = kwargs.get("company", "")
        self.location:        Optional[str] = kwargs.get("location")
        self.work_mode:       Optional[str] = kwargs.get("work_mode")
        self.job_type:        Optional[str] = kwargs.get("job_type")
        self.salary_min:      Optional[int] = kwargs.get("salary_min")
        self.salary_max:      Optional[int] = kwargs.get("salary_max")
        self.description:     str           = kwargs.get("description", "")
        self.required_skills: list[str]     = kwargs.get("required_skills", [])
        self.nice_to_have:    list[str]     = kwargs.get("nice_to_have", [])
        self.exp_years_min:   Optional[int] = kwargs.get("exp_years_min")
        self.exp_years_max:   Optional[int] = kwargs.get("exp_years_max")
        self.education_req:   Optional[str] = kwargs.get("education_req")
        self.posted_at:       Optional[datetime] = kwargs.get("posted_at")

    def generate_id(self) -> str:
        """Generate stable external_id from URL if not provided."""
        return hashlib.md5(self.source_url.encode()).hexdigest()


class BaseCrawler(ABC):
    """Abstract base crawler with shared HTTP utilities."""

    SOURCE_NAME = "base"
    RATE_LIMIT_DELAY = 2.0  # seconds between requests

    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None
        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "en-US,en;q=0.9",
        }

    async def __aenter__(self):
        self.session = aiohttp.ClientSession(headers=self.headers)
        return self

    async def __aexit__(self, *args):
        if self.session:
            await self.session.close()

    @abstractmethod
    async def fetch_jobs(self, keywords: list[str], location: str, max_jobs: int) -> list[JobData]:
        """Fetch jobs matching keywords and location."""
        raise NotImplementedError

    async def _get(self, url: str, params: dict = None) -> Optional[str]:
        """HTTP GET with error handling and rate limiting."""
        await asyncio.sleep(self.RATE_LIMIT_DELAY)
        try:
            async with self.session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=30)) as resp:
                if resp.status == 200:
                    return await resp.text()
                logger.warning("HTTP error", url=url, status=resp.status)
        except asyncio.TimeoutError:
            logger.error("Timeout fetching URL", url=url)
        except Exception as e:
            logger.error("Request failed", url=url, error=str(e))
        return None

    def _parse_html(self, html: str) -> BeautifulSoup:
        return BeautifulSoup(html, "html.parser")

    def _extract_skills(self, text: str) -> list[str]:
        """Extract common tech skills from job description text."""
        TECH_SKILLS = [
            "Python","JavaScript","TypeScript","Java","Go","Rust","C++","C#","Ruby","PHP","Swift","Kotlin",
            "React","Vue","Angular","Next.js","Node.js","FastAPI","Django","Flask","Spring","Laravel",
            "PostgreSQL","MySQL","MongoDB","Redis","Elasticsearch","Cassandra","DynamoDB",
            "Docker","Kubernetes","AWS","Azure","GCP","Terraform","Ansible","Jenkins","GitHub Actions",
            "Machine Learning","Deep Learning","NLP","TensorFlow","PyTorch","scikit-learn","Spark",
            "REST","GraphQL","gRPC","Kafka","RabbitMQ","Git","Linux","Agile","Scrum",
        ]
        text_lower = text.lower()
        return [skill for skill in TECH_SKILLS if skill.lower() in text_lower]

    def _parse_salary(self, text: str) -> tuple[Optional[int], Optional[int]]:
        """Extract salary range from text like '$80k-$120k' or '$100,000 - $150,000'."""
        import re
        text = text.replace(",", "")
        # Match patterns like $80k, $120,000, 80000
        nums = re.findall(r"\$?(\d+)k?", text, re.IGNORECASE)
        if not nums:
            return None, None
        values = []
        for n in nums[:2]:
            val = int(n)
            if val < 1000:  # it's in thousands (e.g., 80k)
                val *= 1000
            values.append(val)
        if len(values) == 1:
            return values[0], None
        return min(values), max(values)
