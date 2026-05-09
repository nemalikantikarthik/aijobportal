"""
Auto-Apply Engine using Playwright
Automatically fills and submits job application forms
"""

import asyncio
import structlog
from typing import Optional
from app.core.config import settings

logger = structlog.get_logger()


class AutoApplyEngine:
    """
    Browser automation engine for submitting job applications.
    Uses Playwright to navigate job portals and fill forms.
    """

    SUPPORTED_SOURCES = {"greenhouse", "lever", "workday", "jobvite", "taleo"}

    def __init__(self):
        self.browser = None
        self.context = None

    async def __aenter__(self):
        from playwright.async_api import async_playwright
        self._playwright = await async_playwright().start()
        self.browser = await self._playwright.chromium.launch(
            headless=True,
            args=["--no-sandbox", "--disable-setuid-sandbox"],
        )
        self.context = await self.browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
            ),
        )
        return self

    async def __aexit__(self, *args):
        if self.browser:
            await self.browser.close()
        if self._playwright:
            await self._playwright.stop()

    async def apply(
        self,
        job_url: str,
        applicant: dict,
        resume_path: str,
        cover_letter: str,
    ) -> dict:
        """
        Attempt to auto-apply to a job posting.

        Args:
            job_url:      The job application URL
            applicant:    User profile data
            resume_path:  Local path to resume file
            cover_letter: Generated cover letter text

        Returns:
            dict with success status and details
        """
        source = self._detect_source(job_url)
        logger.info("Auto-apply started", url=job_url, source=source)

        if source not in self.SUPPORTED_SOURCES:
            return {
                "success": False,
                "method": "unsupported",
                "message": f"Source '{source}' not yet supported for auto-apply",
                "url": job_url,
            }

        page = await self.context.new_page()
        try:
            await page.goto(job_url, wait_until="networkidle", timeout=30000)
            await asyncio.sleep(2)

            handler = self._get_handler(source)
            result = await handler(page, applicant, resume_path, cover_letter)
            return result

        except Exception as e:
            logger.error("Auto-apply failed", url=job_url, error=str(e))
            return {"success": False, "method": source, "message": str(e), "url": job_url}
        finally:
            await page.close()

    def _detect_source(self, url: str) -> str:
        url_lower = url.lower()
        for source in self.SUPPORTED_SOURCES:
            if source in url_lower:
                return source
        return "unknown"

    def _get_handler(self, source: str):
        handlers = {
            "greenhouse": self._apply_greenhouse,
            "lever":      self._apply_lever,
            "workday":    self._apply_workday,
            "jobvite":    self._apply_jobvite,
            "taleo":      self._apply_taleo,
        }
        return handlers.get(source, self._apply_generic)

    async def _apply_greenhouse(self, page, applicant, resume_path, cover_letter) -> dict:
        """Greenhouse ATS form filler."""
        try:
            # Fill basic info
            await self._fill_if_exists(page, "#first_name", applicant.get("first_name", ""))
            await self._fill_if_exists(page, "#last_name", applicant.get("last_name", ""))
            await self._fill_if_exists(page, "#email", applicant.get("email", ""))
            await self._fill_if_exists(page, "#phone", applicant.get("phone", ""))

            # Upload resume
            file_input = page.locator("input[type='file']").first
            if await file_input.count() > 0:
                await file_input.set_input_files(resume_path)
                await asyncio.sleep(2)

            # Cover letter
            cl_area = page.locator("textarea[name*='cover']").first
            if await cl_area.count() > 0:
                await cl_area.fill(cover_letter)

            # Submit
            submit_btn = page.locator("input[type='submit'], button[type='submit']").first
            if await submit_btn.count() > 0:
                await submit_btn.click()
                await page.wait_for_load_state("networkidle", timeout=10000)
                return {"success": True, "method": "greenhouse", "message": "Application submitted"}

        except Exception as e:
            return {"success": False, "method": "greenhouse", "message": str(e)}

        return {"success": False, "method": "greenhouse", "message": "Submit button not found"}

    async def _apply_lever(self, page, applicant, resume_path, cover_letter) -> dict:
        """Lever ATS form filler."""
        try:
            await self._fill_if_exists(page, "input[name='name']", applicant.get("full_name", ""))
            await self._fill_if_exists(page, "input[name='email']", applicant.get("email", ""))
            await self._fill_if_exists(page, "input[name='phone']", applicant.get("phone", ""))

            file_input = page.locator("input[type='file']").first
            if await file_input.count() > 0:
                await file_input.set_input_files(resume_path)
                await asyncio.sleep(2)

            cl_area = page.locator("textarea[name='comments']").first
            if await cl_area.count() > 0:
                await cl_area.fill(cover_letter)

            submit = page.locator("button[type='submit']").first
            if await submit.count() > 0:
                await submit.click()
                await asyncio.sleep(3)
                return {"success": True, "method": "lever", "message": "Application submitted"}
        except Exception as e:
            return {"success": False, "method": "lever", "message": str(e)}
        return {"success": False, "method": "lever", "message": "Could not complete application"}

    async def _apply_workday(self, page, applicant, resume_path, cover_letter) -> dict:
        return {"success": False, "method": "workday", "message": "Workday requires manual login - redirect user"}

    async def _apply_jobvite(self, page, applicant, resume_path, cover_letter) -> dict:
        return {"success": False, "method": "jobvite", "message": "Jobvite support coming soon"}

    async def _apply_taleo(self, page, applicant, resume_path, cover_letter) -> dict:
        return {"success": False, "method": "taleo", "message": "Taleo support coming soon"}

    async def _apply_generic(self, page, applicant, resume_path, cover_letter) -> dict:
        return {"success": False, "method": "generic", "message": "Unsupported ATS platform"}

    async def _fill_if_exists(self, page, selector: str, value: str):
        """Fill a field if it exists on the page."""
        try:
            elem = page.locator(selector).first
            if await elem.count() > 0:
                await elem.fill(value)
        except Exception:
            pass
