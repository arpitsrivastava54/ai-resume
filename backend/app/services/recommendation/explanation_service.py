"""LLM #3 — job match explanations from structured evidence only.

Never invents candidate experience/skills and never alters the numeric match score.
Falls back to a deterministic evidence summary when the LLM is unavailable.
"""

import json
from uuid import UUID

from app.core.config import get_settings
from app.core.exceptions import ProcessingError
from app.schemas.matching import MatchingFeatures
from app.schemas.recommendations import RecommendationExplanation
from app.services.llm.openai_client import chat_json

EXPLANATION_PROMPT_VERSION = "match_explain_v1"

_SYSTEM = """You explain why a job is recommended to a candidate.
Return JSON only:
{
  "summary": "1-3 sentences",
  "strengths": ["strongest match reasons"],
  "gaps": ["meaningful gaps vs requirements"],
  "suggestions": ["actionable tips grounded in gaps"]
}
Rules:
- Use ONLY the provided structured evidence.
- Do not invent experience, skills, projects, or education.
- Do not claim a missing skill is present.
- Do not change, dispute, or restate a different match_score.
- Keep strengths/gaps/suggestions short and specific (max 5 each).
- If evidence is thin, say so briefly rather than fabricating detail.
"""


def build_explanation_evidence(
    *,
    job_id: UUID,
    match_score: float,
    features: MatchingFeatures,
    job_title: str | None = None,
    company: str | None = None,
) -> dict:
    """Compact evidence payload for LLM #3 — not raw profiles."""
    em = features.experience_match
    experience_ok = em.score >= 0.7
    return {
        "job_id": str(job_id),
        "job_title": job_title,
        "company": company,
        "match_score": match_score,
        "matched_skills": features.skill_match.matched_skills,
        "missing_required_skills": features.skill_match.missing_required_skills,
        "related_skill_hits": features.skill_match.related_skill_hits,
        "required_coverage": features.skill_match.required_coverage,
        "preferred_coverage": features.skill_match.preferred_coverage,
        "experience_match": experience_ok,
        "candidate_years": em.candidate_years,
        "required_min_years": em.required_min_years,
        "role_similarity": features.semantic_signals.role_similarity,
        "responsibility_similarity": features.semantic_signals.responsibility_similarity,
        "domain_similarity": features.semantic_signals.domain_similarity,
        "location_match": features.constraint_signals.location_match,
        "work_mode_match": features.constraint_signals.work_mode_match,
        "employment_type_match": features.constraint_signals.employment_type_match,
    }


def explain_job_match(
    *,
    job_id: UUID,
    match_score: float,
    features: MatchingFeatures,
    job_title: str | None = None,
    company: str | None = None,
) -> tuple[RecommendationExplanation, str | None]:
    """Return (explanation, model_used). model_used is None for deterministic fallback."""
    evidence = build_explanation_evidence(
        job_id=job_id,
        match_score=match_score,
        features=features,
        job_title=job_title,
        company=company,
    )
    fallback = build_deterministic_explanation(evidence)

    settings = get_settings()
    try:
        raw = chat_json(
            model=settings.openai_explanation_model,
            system=_SYSTEM,
            user=json.dumps(evidence),
        )
        data = json.loads(raw)
        explanation = RecommendationExplanation(
            summary=str(data.get("summary") or "").strip() or fallback.summary,
            strengths=_clean_list(data.get("strengths"), fallback.strengths),
            gaps=_clean_list(data.get("gaps"), fallback.gaps),
            suggestions=_clean_list(data.get("suggestions"), fallback.suggestions),
        )
        return explanation, settings.openai_explanation_model
    except (ProcessingError, json.JSONDecodeError, TypeError, ValueError):
        # Spec: explanation unavailable → still return score + evidence
        return fallback, None


def build_deterministic_explanation(evidence: dict) -> RecommendationExplanation:
    matched = list(evidence.get("matched_skills") or [])
    missing = list(evidence.get("missing_required_skills") or [])
    score = float(evidence.get("match_score") or 0.0)
    title = evidence.get("job_title") or "this role"

    strengths: list[str] = []
    for skill in matched[:5]:
        strengths.append(f"{skill} experience")
    if evidence.get("experience_match"):
        years = evidence.get("candidate_years")
        strengths.append(f"{years} years of experience aligns with the requirement")
    role_sim = float(evidence.get("role_similarity") or 0.0)
    if role_sim >= 0.75:
        strengths.append("Strong role / responsibility similarity")

    gaps = [f"{skill} is required but not demonstrated" for skill in missing[:5]]
    if not evidence.get("experience_match") and evidence.get("required_min_years") is not None:
        gaps.append(
            f"Experience ({evidence.get('candidate_years')}y) is below "
            f"the stated minimum ({evidence.get('required_min_years')}y)"
        )

    suggestions = [
        f"Add relevant {skill} experience to the profile if applicable."
        for skill in missing[:3]
    ]
    if not suggestions and gaps:
        suggestions.append("Strengthen the profile sections that relate to the listed gaps.")

    if score >= 80:
        tone = f"Strong alignment with {title}."
    elif score >= 60:
        tone = f"Solid partial fit for {title}, with a few gaps to address."
    else:
        tone = f"Limited fit for {title} based on current evidence."

    summary_bits = [tone]
    if matched:
        summary_bits.append("Matched skills: " + ", ".join(matched[:4]) + ".")
    if missing:
        summary_bits.append("Key gaps: " + ", ".join(missing[:3]) + ".")

    return RecommendationExplanation(
        summary=" ".join(summary_bits),
        strengths=strengths[:5],
        gaps=gaps[:5],
        suggestions=suggestions[:5],
    )


def _clean_list(value, fallback: list[str]) -> list[str]:
    if not isinstance(value, list):
        return fallback
    cleaned = [str(item).strip() for item in value if str(item).strip()]
    return (cleaned or fallback)[:5]
