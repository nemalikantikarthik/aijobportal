"""Tests for resume parsing service"""
import pytest
from app.services.ai.resume_parser import ResumeParserService


def test_ats_score_complete_resume():
    parser = ResumeParserService()
    parsed = {
        "email":    "test@example.com",
        "phone":    "+1234567890",
        "location": "New York",
        "linkedin": "linkedin.com/in/test",
        "summary":  "Experienced software engineer with 5 years building scalable systems.",
        "skills":   ["Python", "FastAPI", "Docker", "AWS", "PostgreSQL", "Redis", "React", "TypeScript", "Kubernetes", "Git", "CI/CD"],
        "experience": [
            {"title": "Senior Engineer", "company": "FAANG", "start_date": "2021-01", "end_date": None, "current": True},
            {"title": "Engineer",        "company": "Startup", "start_date": "2019-06", "end_date": "2020-12"},
            {"title": "Junior Engineer", "company": "Agency",  "start_date": "2018-01", "end_date": "2019-05"},
        ],
        "education": [{"degree": "Bachelor", "field": "Computer Science", "institution": "MIT", "graduation_year": 2018}],
    }
    raw_text = "Increased performance by 40%. Led team of 5 engineers. $2M revenue impact."
    score, feedback = parser._calculate_ats_score(parsed, raw_text)
    assert score >= 80, f"Expected >= 80 but got {score}"
    assert isinstance(feedback, list)


def test_ats_score_empty_resume():
    parser = ResumeParserService()
    parsed = {"email": "", "phone": "", "skills": [], "experience": [], "education": []}
    score, feedback = parser._calculate_ats_score(parsed, "")
    assert score < 30
    assert len(feedback) > 3


def test_regex_parse_extracts_email():
    parser = ResumeParserService()
    text = "John Doe\njohn.doe@example.com\n+1 555-000-1234\nSoftware Engineer"
    result = parser._regex_parse(text)
    assert result["email"] == "john.doe@example.com"


def test_skill_extraction():
    from app.services.crawler.base_crawler import BaseCrawler

    class TestCrawler(BaseCrawler):
        SOURCE_NAME = "test"
        async def fetch_jobs(self, *a, **kw): return []

    crawler = TestCrawler()
    skills = crawler._extract_skills("Looking for someone with Python, Docker, and AWS experience")
    assert "Python" in skills
    assert "Docker" in skills
    assert "AWS" in skills


def test_salary_parse():
    from app.services.crawler.base_crawler import BaseCrawler

    class TestCrawler(BaseCrawler):
        SOURCE_NAME = "test"
        async def fetch_jobs(self, *a, **kw): return []

    crawler = TestCrawler()
    assert crawler._parse_salary("$80k - $120k") == (80000, 120000)
    assert crawler._parse_salary("$100,000 to $150,000") == (100000, 150000)
    assert crawler._parse_salary("") == (None, None)
