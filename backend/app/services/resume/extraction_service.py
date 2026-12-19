"""LLM #1 — convert raw resume text into structured JSON. Does not score or match."""

import json

from pydantic import ValidationError

from app.core.config import get_settings
from app.core.exceptions import ProcessingError
from app.schemas.structured_resume import StructuredResumeData
from app.services.llm.openai_client import chat_json

PROMPT_VERSION = "1.0.0"
SCHEMA_VERSION = "1.0.0"

_SYSTEM_PROMPT = """You extract structured data from a resume.

Rules:
- Use only facts present in the resume text.
- Do not invent employers, skills, dates, metrics, degrees, or certifications.
- If a field is missing or unclear, use null or an empty list.
- Keep description text close to the source wording.
- Dates should be YYYY-MM when possible; otherwise null.
- skills must be a flat list of strings as written/implied in the resume.
- Return a single JSON object matching this shape:
{
  "identity": {
    "name": string|null,
    "email": string|null,
    "phone": string|null,
    "location": {"city": string|null, "state": string|null, "country": string|null}|null,
    "social_links": {"linkedin": string|null, "github": string|null, "portfolio": string|null}|null
  },
  "professional_summary": string|null,
  "experience": [
    {
      "company": string|null,
      "title": string|null,
      "location": {"city": string|null, "state": string|null, "country": string|null}|null,
      "start_date": string|null,
      "end_date": string|null,
      "current": boolean,
      "description": string|null
    }
  ],
  "skills": [string],
  "projects": [
    {"name": string|null, "description": string|null, "technologies": [string]}
  ],
  "education": [
    {
      "institution": string|null,
      "degree": string|null,
      "field_of_study": string|null,
      "location": {"city": string|null, "state": string|null, "country": string|null}|null,
      "start_date": string|null,
      "end_date": string|null,
      "description": string|null
    }
  ],
  "achievements": [{"title": string|null, "description": string|null}],
  "certifications": [
    {
      "name": string|null,
      "issuer": string|null,
      "issue_date": string|null,
      "expiry_date": string|null,
      "credential_id": string|null,
      "credential_url": string|null,
      "description": string|null
    }
  ]
}
"""


def extract_structured_resume(raw_text: str) -> tuple[StructuredResumeData, str]:
    """Returns (validated data, model_used)."""
    if not raw_text or not raw_text.strip():
        raise ProcessingError("Cannot extract from empty resume text")

    settings = get_settings()
    model = settings.openai_extraction_model

    raw_json = chat_json(
        model=model,
        system=_SYSTEM_PROMPT,
        user=f"Resume text:\n\n{raw_text}",
    )

    try:
        payload = json.loads(raw_json)
    except json.JSONDecodeError as exc:
        raise ProcessingError(
            "LLM returned invalid JSON",
            details={"reason": str(exc)},
        ) from exc

    try:
        data = StructuredResumeData.model_validate(payload)
    except ValidationError as exc:
        raise ProcessingError(
            "LLM JSON failed schema validation",
            details={"errors": exc.errors()},
        ) from exc

    return data, model
