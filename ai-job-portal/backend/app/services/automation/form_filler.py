"""
Form Filler Utilities
Helper functions for intelligently filling web application forms
"""
import re
import asyncio
import structlog
from typing import Optional

logger = structlog.get_logger()


class FormFiller:
    """
    Intelligently fills job application form fields by matching
    label text to known applicant data.
    """

    FIELD_PATTERNS = {
        "first_name":   [r"first.?name", r"given.?name", r"fname"],
        "last_name":    [r"last.?name", r"surname", r"family.?name", r"lname"],
        "full_name":    [r"full.?name", r"your.?name", r"^name$"],
        "email":        [r"email", r"e-mail", r"electronic.?mail"],
        "phone":        [r"phone", r"mobile", r"cell", r"telephone", r"contact.?number"],
        "location":     [r"city", r"location", r"address", r"where.?are.?you"],
        "linkedin":     [r"linkedin", r"linked.in"],
        "github":       [r"github", r"git.?hub"],
        "portfolio":    [r"portfolio", r"website", r"personal.?site"],
        "experience":   [r"years?.?of.?experience", r"how.?long"],
        "salary":       [r"salary.?expect", r"desired.?salary", r"compensation"],
        "start_date":   [r"start.?date", r"available", r"earliest"],
        "cover_letter": [r"cover.?letter", r"why.?join", r"motivation", r"additional.?info"],
    }

    def __init__(self, applicant: dict):
        self.applicant = applicant

    async def fill_page(self, page) -> int:
        """
        Scan all visible inputs/textareas on a page and fill matching ones.
        Returns number of fields filled.
        """
        filled = 0
        inputs = await page.query_selector_all("input:not([type='hidden']):not([type='submit']):not([type='file']), textarea, select")
        for elem in inputs:
            try:
                value = await self._get_value_for_element(page, elem)
                if value:
                    tag = await elem.evaluate("el => el.tagName.toLowerCase()")
                    input_type = await elem.get_attribute("type") or "text"
                    if tag == "select":
                        await self._handle_select(elem, value)
                    elif input_type in ("radio", "checkbox"):
                        pass  # Skip complex inputs
                    else:
                        await elem.fill(str(value))
                    filled += 1
                    await asyncio.sleep(0.1)
            except Exception:
                continue
        return filled

    async def _get_value_for_element(self, page, elem) -> Optional[str]:
        """Determine the correct value for a form field."""
        # Get all identifying attributes
        attrs = {}
        for attr in ("id", "name", "placeholder", "aria-label", "class"):
            val = await elem.get_attribute(attr) or ""
            attrs[attr] = val.lower()

        # Try to find associated label
        label_text = await self._get_label_text(page, elem)
        search_text = " ".join([
            attrs.get("id", ""),
            attrs.get("name", ""),
            attrs.get("placeholder", ""),
            attrs.get("aria-label", ""),
            label_text.lower(),
        ])

        for field_key, patterns in self.FIELD_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, search_text, re.IGNORECASE):
                    return self._get_applicant_value(field_key)
        return None

    async def _get_label_text(self, page, elem) -> str:
        try:
            elem_id = await elem.get_attribute("id")
            if elem_id:
                label = await page.query_selector(f"label[for='{elem_id}']")
                if label:
                    return await label.inner_text()
            # Try parent label
            return await elem.evaluate(
                "el => el.closest('label')?.innerText || el.closest('[class*=field]')?.querySelector('label')?.innerText || ''"
            )
        except Exception:
            return ""

    def _get_applicant_value(self, field_key: str) -> Optional[str]:
        a = self.applicant
        name_parts = (a.get("full_name", "") or "").split()
        mapping = {
            "first_name":   name_parts[0] if name_parts else "",
            "last_name":    name_parts[-1] if len(name_parts) > 1 else "",
            "full_name":    a.get("full_name", ""),
            "email":        a.get("email", ""),
            "phone":        a.get("phone", ""),
            "location":     a.get("location", ""),
            "linkedin":     a.get("linkedin_url", ""),
            "github":       a.get("github_url", ""),
            "portfolio":    a.get("portfolio_url", ""),
            "experience":   str(a.get("experience_years", "")),
            "salary":       str(a.get("salary_min", "")) if a.get("salary_min") else "",
            "cover_letter": a.get("cover_letter", ""),
            "start_date":   "Immediately",
        }
        return mapping.get(field_key) or None

    async def _handle_select(self, elem, value: str):
        """Select the best matching option in a <select> element."""
        options = await elem.query_selector_all("option")
        value_lower = value.lower()
        for opt in options:
            opt_text = (await opt.inner_text()).lower()
            opt_val  = (await opt.get_attribute("value") or "").lower()
            if value_lower in opt_text or value_lower in opt_val:
                await elem.select_option(value=await opt.get_attribute("value"))
                return
