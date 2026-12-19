"""LLM #3 — explain a resume score from structured evidence. Never changes the score."""

import json

from app.core.config import get_settings
from app.core.exceptions import ProcessingError
from app.services.llm.openai_client import chat_json

_SYSTEM = """You explain a resume quality score to a job seeker.
Return JSON:
{
  "explanation": "2-4 sentences",
  "suggestions": ["actionable tip", "..."]
}
Rules:
- Do not invent experience or skills.
- Do not change or dispute the numeric score.
- Be specific and actionable.
- Keep suggestions grounded in the provided weaknesses/evidence.
"""


def explain_resume_score(
    *,
    overall_score: float,
    strengths: list[str],
    weaknesses: list[str],
    breakdown: dict,
) -> tuple[str, list[str]]:
    settings = get_settings()
    payload = {
        "overall_score": overall_score,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "breakdown": breakdown,
    }
    raw = chat_json(
        model=settings.openai_explanation_model,
        system=_SYSTEM,
        user=json.dumps(payload),
    )
    try:
        data = json.loads(raw)
        explanation = str(data.get("explanation") or "").strip()
        suggestions = [str(s).strip() for s in (data.get("suggestions") or []) if str(s).strip()]
    except Exception as exc:
        raise ProcessingError(
            "Failed to parse score explanation",
            details={"reason": str(exc)},
        ) from exc

    if not explanation:
        raise ProcessingError("Explanation model returned empty text")
    return explanation, suggestions[:5]
