"""Tests for job matching and listing"""
import pytest
from app.services.ai.job_matcher import JobMatcherService


def test_perfect_skills_match():
    matcher = JobMatcherService()
    result = matcher.calculate_score(
        user_skills=["Python", "FastAPI", "PostgreSQL", "Docker", "AWS"],
        user_experience_years=5,
        user_education_level="bachelor",
        user_location="New York",
        user_salary_min=100000,
        user_salary_max=150000,
        job_required_skills=["Python", "FastAPI", "PostgreSQL"],
        job_nice_to_have=["Docker"],
        job_exp_years_min=3,
        job_exp_years_max=7,
        job_education_required="bachelor",
        job_location="New York",
        job_work_mode="onsite",
        job_salary_min=110000,
        job_salary_max=140000,
        user_preferred_locations=["New York"],
    )
    assert result["total_score"] >= 80
    assert "Python" in result["matched_skills"]


def test_no_skills_match():
    matcher = JobMatcherService()
    result = matcher.calculate_score(
        user_skills=["Python", "Django"],
        user_experience_years=2,
        user_education_level="bachelor",
        user_location="Remote",
        user_salary_min=None,
        user_salary_max=None,
        job_required_skills=["Java", "Spring", "Oracle"],
        job_nice_to_have=[],
        job_exp_years_min=5,
        job_exp_years_max=None,
        job_education_required=None,
        job_location="San Francisco",
        job_work_mode="onsite",
        job_salary_min=None,
        job_salary_max=None,
        user_preferred_locations=[],
    )
    assert result["total_score"] < 50
    assert len(result["missing_skills"]) > 0


def test_remote_job_location_score():
    matcher = JobMatcherService()
    result = matcher.calculate_score(
        user_skills=["Python"],
        user_experience_years=3,
        user_education_level="",
        user_location="India",
        user_salary_min=None,
        user_salary_max=None,
        job_required_skills=["Python"],
        job_nice_to_have=[],
        job_exp_years_min=2,
        job_exp_years_max=5,
        job_education_required=None,
        job_location="Anywhere",
        job_work_mode="remote",
        job_salary_min=None,
        job_salary_max=None,
        user_preferred_locations=["Remote"],
    )
    assert result["breakdown"]["location"] == 100.0
