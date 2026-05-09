"""
AI Job Matching Engine
Scores job-user compatibility using NLP and semantic similarity
"""

import json
import re
from typing import Optional
import structlog

from app.core.config import settings

logger = structlog.get_logger()


class JobMatcherService:
    """
    Calculates a match score (0-100) between a user profile/resume and a job posting.

    Scoring breakdown:
      - Skills match:      40%
      - Experience match:  25%
      - Education match:   15%
      - Location match:    10%
      - Salary match:      10%
    """

    WEIGHTS = {
        "skills": 0.40,
        "experience": 0.25,
        "education": 0.15,
        "location": 0.10,
        "salary": 0.10,
    }

    def __init__(self):
        self._model = None  # lazy-load sentence transformer

    def _get_model(self):
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                self._model = SentenceTransformer("all-MiniLM-L6-v2")
            except Exception:
                logger.warning("SentenceTransformer unavailable, using keyword matching")
        return self._model

    def calculate_score(
        self,
        user_skills: list[str],
        user_experience_years: float,
        user_education_level: str,
        user_location: str,
        user_salary_min: Optional[int],
        user_salary_max: Optional[int],
        job_required_skills: list[str],
        job_nice_to_have: list[str],
        job_exp_years_min: Optional[int],
        job_exp_years_max: Optional[int],
        job_education_required: Optional[str],
        job_location: Optional[str],
        job_work_mode: Optional[str],
        job_salary_min: Optional[int],
        job_salary_max: Optional[int],
        user_preferred_locations: list[str],
        job_description: str = "",
    ) -> dict:
        """Return full scoring breakdown and total score."""

        skills_score     = self._score_skills(user_skills, job_required_skills, job_nice_to_have, job_description)
        experience_score = self._score_experience(user_experience_years, job_exp_years_min, job_exp_years_max)
        education_score  = self._score_education(user_education_level, job_education_required)
        location_score   = self._score_location(user_location, user_preferred_locations, job_location, job_work_mode)
        salary_score     = self._score_salary(user_salary_min, user_salary_max, job_salary_min, job_salary_max)

        total = (
            skills_score     * self.WEIGHTS["skills"] +
            experience_score * self.WEIGHTS["experience"] +
            education_score  * self.WEIGHTS["education"] +
            location_score   * self.WEIGHTS["location"] +
            salary_score     * self.WEIGHTS["salary"]
        )

        matched_skills  = self._get_matched_skills(user_skills, job_required_skills)
        missing_skills  = self._get_missing_skills(user_skills, job_required_skills)

        return {
            "total_score": round(total, 1),
            "breakdown": {
                "skills":     round(skills_score, 1),
                "experience": round(experience_score, 1),
                "education":  round(education_score, 1),
                "location":   round(location_score, 1),
                "salary":     round(salary_score, 1),
            },
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
        }

    # ── Individual Scorers ──────────────────────────────────────────────────

    def _score_skills(self, user_skills, required, nice_to_have, description) -> float:
        if not required and not description:
            return 60.0

        user_set = {s.lower().strip() for s in user_skills}

        if required:
            req_set = {s.lower().strip() for s in required}
            exact_match = len(user_set & req_set) / max(len(req_set), 1)
        else:
            # Extract skills from description via keyword matching
            desc_skills = self._extract_skills_from_text(description)
            req_set = desc_skills
            exact_match = len(user_set & req_set) / max(len(req_set), 1) if req_set else 0.5

        # Bonus for nice-to-have
        bonus = 0.0
        if nice_to_have:
            nth_set = {s.lower().strip() for s in nice_to_have}
            bonus = (len(user_set & nth_set) / max(len(nth_set), 1)) * 0.15

        # Semantic similarity bonus using sentence transformers
        semantic_bonus = 0.0
        model = self._get_model()
        if model and description:
            try:
                import numpy as np
                user_text = " ".join(user_skills)
                embeddings = model.encode([user_text, description])
                cos_sim = float(
                    np.dot(embeddings[0], embeddings[1]) /
                    (np.linalg.norm(embeddings[0]) * np.linalg.norm(embeddings[1]))
                )
                semantic_bonus = cos_sim * 10  # max 10 point bonus
            except Exception:
                pass

        return min(100, (exact_match * 85) + (bonus * 100) + semantic_bonus)

    def _score_experience(self, user_years, min_years, max_years) -> float:
        if min_years is None:
            return 75.0
        if user_years >= min_years:
            if max_years and user_years > max_years * 1.5:
                return 70.0  # Overqualified penalty
            return 100.0
        ratio = user_years / max(min_years, 1)
        return round(ratio * 80, 1)

    def _score_education(self, user_level: str, required: Optional[str]) -> float:
        if not required:
            return 80.0
        levels = {"high school": 1, "associate": 2, "bachelor": 3, "master": 4, "phd": 5, "doctorate": 5}
        user_l = self._parse_education_level(user_level, levels)
        req_l  = self._parse_education_level(required, levels)
        if user_l >= req_l:
            return 100.0
        return max(0, 100 - (req_l - user_l) * 25)

    def _score_location(self, user_location, preferred_locations, job_location, work_mode) -> float:
        if work_mode in ("remote", "REMOTE"):
            return 100.0
        if not job_location:
            return 75.0
        job_loc_lower = job_location.lower()
        all_locs = [user_location.lower()] + [l.lower() for l in (preferred_locations or [])]
        if any(loc in job_loc_lower or job_loc_lower in loc for loc in all_locs if loc):
            return 100.0
        return 30.0

    def _score_salary(self, u_min, u_max, j_min, j_max) -> float:
        if not j_min and not j_max:
            return 75.0
        if not u_min and not u_max:
            return 75.0
        u_mid = ((u_min or 0) + (u_max or u_min or 0)) / 2
        j_mid = ((j_min or 0) + (j_max or j_min or 0)) / 2
        if u_mid == 0 or j_mid == 0:
            return 75.0
        ratio = min(u_mid, j_mid) / max(u_mid, j_mid)
        return round(ratio * 100, 1)

    # ── Helpers ─────────────────────────────────────────────────────────────

    def _extract_skills_from_text(self, text: str) -> set:
        common = {
            "python","javascript","typescript","react","node","java","go","rust","c++","c#",
            "sql","postgresql","mysql","mongodb","redis","docker","kubernetes","aws","azure","gcp",
            "git","linux","rest","graphql","fastapi","django","flask","spring","vue","angular",
            "tensorflow","pytorch","machine learning","deep learning","nlp","data science",
        }
        text_lower = text.lower()
        return {skill for skill in common if skill in text_lower}

    def _get_matched_skills(self, user_skills, required_skills) -> list:
        user_set = {s.lower() for s in user_skills}
        return [s for s in required_skills if s.lower() in user_set]

    def _get_missing_skills(self, user_skills, required_skills) -> list:
        user_set = {s.lower() for s in user_skills}
        return [s for s in required_skills if s.lower() not in user_set]

    def _parse_education_level(self, text: str, levels: dict) -> int:
        if not text:
            return 0
        text = text.lower()
        for key, val in sorted(levels.items(), key=lambda x: -x[1]):
            if key in text:
                return val
        return 1
