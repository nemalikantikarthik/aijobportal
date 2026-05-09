"""
AI Cover Letter Generator
Generates personalized cover letters using OpenAI GPT
"""

import structlog
from app.core.config import settings

logger = structlog.get_logger()


class CoverLetterService:
    def __init__(self):
        self.client = None
        try:
            from openai import AsyncOpenAI
            self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        except Exception as e:
            logger.warning("OpenAI client init failed", error=str(e))

    async def generate(
        self,
        user_name: str,
        user_skills: list[str],
        user_experience: list[dict],
        job_title: str,
        company_name: str,
        job_description: str,
        match_score: float,
        missing_skills: list[str],
    ) -> str:
        """Generate a tailored cover letter for a specific job."""
        if not self.client:
            return self._fallback_template(user_name, job_title, company_name, user_skills)

        # Summarize experience
        exp_summary = ""
        if user_experience:
            recent = user_experience[:3]
            exp_summary = "; ".join(
                f"{e.get('title','Role')} at {e.get('company','Company')}"
                for e in recent
            )

        prompt = f"""
Write a professional, compelling cover letter for the following:

Candidate: {user_name}
Skills: {', '.join(user_skills[:15])}
Recent Experience: {exp_summary or 'Not provided'}
Match Score: {match_score}%

Job Title: {job_title}
Company: {company_name}
Job Description (excerpt):
{job_description[:1500]}

Instructions:
- Write 3-4 paragraphs, professional but enthusiastic tone
- Opening: express interest and briefly state fit
- Middle: highlight 2-3 most relevant skills/achievements from experience
- If match score < 85, address any skill gaps positively (willingness to learn)
- Closing: call to action for interview
- Do NOT use generic phrases like "I am writing to express my interest"
- Personalize specifically to {company_name} and the {job_title} role
- Keep under 350 words
- Do NOT include date, address headers, or signature — just the letter body paragraphs
"""

        try:
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are an expert career coach who writes compelling, personalized cover letters."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.7,
                max_tokens=600,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error("Cover letter generation failed", error=str(e))
            return self._fallback_template(user_name, job_title, company_name, user_skills)

    def _fallback_template(self, name: str, job_title: str, company: str, skills: list[str]) -> str:
        top_skills = ", ".join(skills[:5]) if skills else "relevant technical skills"
        return f"""I am excited to apply for the {job_title} position at {company}. With expertise in {top_skills}, I am confident I can make a meaningful contribution to your team.

Throughout my career, I have developed strong technical capabilities and a proven track record of delivering results. I am particularly drawn to {company} because of its reputation for innovation and excellence.

I would welcome the opportunity to discuss how my background aligns with your needs. Thank you for considering my application.

Best regards,
{name}"""
