"""Email notification service using SendGrid"""

import structlog
from app.core.config import settings

logger = structlog.get_logger()


class EmailService:
    def __init__(self):
        self.client = None
        if settings.SENDGRID_API_KEY:
            try:
                import sendgrid
                self.client = sendgrid.SendGridAPIClient(api_key=settings.SENDGRID_API_KEY)
            except ImportError:
                logger.warning("sendgrid not installed")

    async def send(self, to_email: str, subject: str, html_body: str) -> bool:
        if not self.client:
            logger.info("Email (mock)", to=to_email, subject=subject)
            return True
        try:
            from sendgrid.helpers.mail import Mail
            msg = Mail(
                from_email=(settings.FROM_EMAIL, settings.FROM_NAME),
                to_emails=to_email,
                subject=subject,
                html_content=html_body,
            )
            response = self.client.send(msg)
            return response.status_code in (200, 202)
        except Exception as e:
            logger.error("Email send failed", error=str(e))
            return False

    async def send_application_confirmation(self, to_email: str, user_name: str, job_title: str, company: str):
        subject = f"✅ Application Submitted: {job_title} at {company}"
        body = f"""
        <h2>Application Submitted!</h2>
        <p>Hi {user_name},</p>
        <p>Your application for <strong>{job_title}</strong> at <strong>{company}</strong> has been submitted successfully.</p>
        <p>We'll notify you of any updates. Good luck!</p>
        <br><p>— AI Job Portal Team</p>
        """
        await self.send(to_email, subject, body)

    async def send_interview_alert(self, to_email: str, user_name: str, job_title: str, company: str):
        subject = f"🎉 Interview Opportunity: {job_title} at {company}"
        body = f"""
        <h2>Interview Invitation!</h2>
        <p>Hi {user_name},</p>
        <p>Great news! You have received an interview invitation for <strong>{job_title}</strong> at <strong>{company}</strong>.</p>
        <p>Log in to your dashboard to view details and update your application status.</p>
        <br><p>— AI Job Portal Team</p>
        """
        await self.send(to_email, subject, body)

    async def send_daily_digest(self, to_email: str, user_name: str, stats: dict):
        subject = "📊 Your Daily Job Application Report"
        body = f"""
        <h2>Daily Report for {user_name}</h2>
        <ul>
          <li>Applications today: {stats.get('today', 0)}</li>
          <li>Total applications: {stats.get('total', 0)}</li>
          <li>Interviews: {stats.get('interviews', 0)}</li>
          <li>Avg match score: {stats.get('avg_score', 0)}%</li>
        </ul>
        <p>Log in to your dashboard for full details.</p>
        """
        await self.send(to_email, subject, body)
