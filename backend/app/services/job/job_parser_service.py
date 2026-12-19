"""LLM extraction of structured job requirements from a raw JD."""

import json

from pydantic import ValidationError

from app.core.config import get_settings
from app.core.exceptions import ProcessingError
from app.schemas.job_profile import JobProfileData
from app.services.llm.openai_client import chat_json

PROMPT_VERSION = "1.0.0"
SCHEMA_VERSION = "1.0.0"

_SYSTEM = """You extract structured job requirements from a job description.
Return JSON matching:
{
  "job_information": {
    "title": string|null,
    "company": string|null,
    "description": string|null,
    "employment_type": "full_time"|"part_time"|"contract"|"internship"|null,
    "work_mode": "remote"|"hybrid"|"onsite"|null,
    "location": {"city": string|null, "state": string|null, "country": string|null}|null,
    "salary_range": {"min": number|null, "max": number|null, "currency": string|null, "period": string|null}|null
  },
  "professional_requirements": {
    "experience": {"min_years": number|null, "max_years": number|null},
    "required_skills": [string],
    "preferred_skills": [string],
    "education": [{"degree": string|null, "field_of_study": string|null}],
    "certifications": [string]
  },
  "responsibilities": [string],
  "domains": [string],
  "metadata": {
    "source": string|null,
    "source_job_id": string|null,
    "job_url": string|null,
    "posted_date": string|null,
    "expiry_date": string|null
  }
}
Rules:
- Use only facts present in the JD.
- Keep required_skills and preferred_skills separate.
- Do not invent skills or requirements.
- Prefer null / empty lists when unclear.
"""


def parse_job_description(
    raw_description: str,
    *,
    title_hint: str | None = None,
    company_hint: str | None = None,
) -> tuple[JobProfileData, str]:
    if not raw_description.strip():
        raise ProcessingError("Job description is empty")

    settings = get_settings()
    model = settings.openai_extraction_model
    hints = []
    if title_hint:
        hints.append(f"Title hint: {title_hint}")
    if company_hint:
        hints.append(f"Company hint: {company_hint}")
    hint_block = ("\n".join(hints) + "\n\n") if hints else ""

    raw = chat_json(
        model=model,
        system=_SYSTEM,
        user=f"{hint_block}Job description:\n\n{raw_description}",
    )
    try:
        payload = json.loads(raw)
        data = JobProfileData.model_validate(payload)
    except (json.JSONDecodeError, ValidationError) as exc:
        raise ProcessingError(
            "Job parsing failed schema validation",
            details={"reason": str(exc)},
        ) from exc

    # Preserve original JD text in description when model leaves it empty
    if not data.job_information.description:
        data.job_information.description = raw_description.strip()

    return data, model
