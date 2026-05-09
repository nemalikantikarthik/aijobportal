"""
AI Resume Parser Service
Extracts structured data from PDF/DOCX resumes using OpenAI + spaCy
"""

import json
import re
from pathlib import Path
from typing import Optional
import structlog

from app.core.config import settings

logger = structlog.get_logger()


class ResumeParserService:
    """Parses resume files and extracts structured information."""

    def __init__(self):
        self.client = None
        self._init_openai()

    def _init_openai(self):
        try:
            from openai import AsyncOpenAI
            self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        except Exception as e:
            logger.warning("OpenAI client init failed", error=str(e))

    async def parse(self, file_path: str) -> dict:
        """Main entry point: extract text then parse with AI."""
        raw_text = self._extract_text(file_path)
        if not raw_text:
            return self._empty_result()

        structured = await self._ai_parse(raw_text)
        ats_score, ats_feedback = self._calculate_ats_score(structured, raw_text)
        structured["ats_score"] = ats_score
        structured["ats_feedback"] = ats_feedback
        structured["raw_text"] = raw_text
        return structured

    def _extract_text(self, file_path: str) -> str:
        """Extract plain text from PDF or DOCX."""
        path = Path(file_path)
        if not path.exists():
            return ""

        ext = path.suffix.lower()
        try:
            if ext == ".pdf":
                return self._extract_pdf(file_path)
            elif ext == ".docx":
                return self._extract_docx(file_path)
        except Exception as e:
            logger.error("Text extraction failed", path=file_path, error=str(e))
        return ""

    def _extract_pdf(self, file_path: str) -> str:
        import fitz  # PyMuPDF
        doc = fitz.open(file_path)
        return "\n".join(page.get_text() for page in doc)

    def _extract_docx(self, file_path: str) -> str:
        from docx import Document
        doc = Document(file_path)
        return "\n".join(para.text for para in doc.paragraphs)

    async def _ai_parse(self, raw_text: str) -> dict:
        """Use OpenAI to extract structured resume data."""
        if not self.client:
            return self._regex_parse(raw_text)

        prompt = f"""
Extract structured information from this resume text. Return ONLY valid JSON with this exact schema:
{{
  "name": "Full Name",
  "email": "email@example.com",
  "phone": "+1234567890",
  "location": "City, State",
  "linkedin": "linkedin.com/in/...",
  "github": "github.com/...",
  "summary": "Professional summary text",
  "skills": ["Python", "React", "Docker"],
  "experience": [
    {{
      "title": "Job Title",
      "company": "Company Name",
      "start_date": "2020-01",
      "end_date": "2023-06",
      "current": false,
      "description": "Key responsibilities and achievements",
      "technologies": ["Python", "AWS"]
    }}
  ],
  "education": [
    {{
      "degree": "Bachelor of Science",
      "field": "Computer Science",
      "institution": "University Name",
      "graduation_year": 2020,
      "gpa": 3.8
    }}
  ],
  "certifications": [
    {{ "name": "AWS Certified Developer", "issuer": "Amazon", "year": 2022 }}
  ],
  "languages": ["English", "Spanish"],
  "total_experience_years": 5
}}

Resume text:
{raw_text[:4000]}
"""
        try:
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0,
                max_tokens=2000,
            )
            content = response.choices[0].message.content.strip()
            # Strip markdown code fences if present
            content = re.sub(r"^```json\s*|```$", "", content, flags=re.MULTILINE).strip()
            return json.loads(content)
        except Exception as e:
            logger.error("AI parsing failed", error=str(e))
            return self._regex_parse(raw_text)

    def _regex_parse(self, text: str) -> dict:
        """Fallback: basic regex-based extraction."""
        email = re.findall(r"[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}", text)
        phone = re.findall(r"[\+\(]?[1-9][0-9 .\-\(\)]{8,}[0-9]", text)
        return {
            "name": "",
            "email": email[0] if email else "",
            "phone": phone[0] if phone else "",
            "location": "",
            "summary": "",
            "skills": [],
            "experience": [],
            "education": [],
            "certifications": [],
            "languages": [],
            "total_experience_years": 0,
        }

    def _calculate_ats_score(self, parsed: dict, raw_text: str) -> tuple[float, list]:
        """Calculate ATS compatibility score and return feedback."""
        score = 0.0
        feedback = []

        # Check contact info (20 pts)
        if parsed.get("email"):
            score += 5
        else:
            feedback.append("Add your email address")
        if parsed.get("phone"):
            score += 5
        else:
            feedback.append("Add your phone number")
        if parsed.get("location"):
            score += 5
        else:
            feedback.append("Add your location/city")
        if parsed.get("linkedin"):
            score += 5
        else:
            feedback.append("Add your LinkedIn profile URL")

        # Skills section (20 pts)
        skills = parsed.get("skills", [])
        if len(skills) >= 10:
            score += 20
        elif len(skills) >= 5:
            score += 12
            feedback.append("Add more skills (aim for 10+)")
        else:
            score += 5
            feedback.append("Skills section is sparse - add technical skills")

        # Experience (30 pts)
        exp = parsed.get("experience", [])
        if len(exp) >= 3:
            score += 30
        elif len(exp) >= 1:
            score += 20
            feedback.append("Add more work experience entries")
        else:
            feedback.append("No work experience detected")

        # Education (15 pts)
        if parsed.get("education"):
            score += 15
        else:
            feedback.append("Add your education details")

        # Summary (10 pts)
        if parsed.get("summary") and len(parsed["summary"]) > 50:
            score += 10
        else:
            feedback.append("Add a professional summary (2-3 sentences)")

        # Quantified achievements (5 pts)
        if re.search(r"\d+%|\$[\d,]+|\d+ (million|thousand|users|clients)", raw_text, re.IGNORECASE):
            score += 5
        else:
            feedback.append("Add quantified achievements (e.g., 'Increased performance by 40%')")

        return round(score, 1), feedback

    def _empty_result(self) -> dict:
        return {
            "name": "", "email": "", "phone": "", "location": "",
            "summary": "", "skills": [], "experience": [],
            "education": [], "certifications": [], "languages": [],
            "total_experience_years": 0, "ats_score": 0, "ats_feedback": [],
        }
