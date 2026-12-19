"""Extract deterministic + semantic features from a Candidate Profile.

Semantic features are signals only — they never become the final resume score.
"""

import json
import re
from datetime import datetime

from pydantic import ValidationError

from app.core.config import get_settings
from app.core.exceptions import ProcessingError
from app.schemas.candidate_profile import MergedCandidateProfile
from app.schemas.features import (
    CandidateFeaturesData,
    DeterministicFeatures,
    SemanticFeatures,
)
from app.services.llm.openai_client import chat_json

FEATURE_VERSION = "1.0.0"

_METRIC_PATTERN = re.compile(
    r"(\d+(\.\d+)?\s*%|\b\d+(\.\d+)?\s*(k|m|million|billion)?\+?\b)",
    re.IGNORECASE,
)

_SEMANTIC_SYSTEM = """You rate resume quality signals from 0.0 to 1.0.
Return JSON only:
{
  "technical_depth": number,
  "impact_strength": number,
  "specificity": number,
  "leadership_signal": number
}
Rules:
- Use only evidence in the provided profile text.
- Do not invent achievements.
- technical_depth: depth/breadth of technical skills and concrete tech usage.
- impact_strength: measurable outcomes and business/engineering impact.
- specificity: concrete details vs vague buzzwords.
- leadership_signal: mentoring, ownership, leading initiatives (0 if none).
"""


def compute_experience_years(profile: MergedCandidateProfile) -> float:
    """Public helper reused by matching (Step 11)."""
    return _compute_experience_years(profile)


def extract_deterministic_features(profile: MergedCandidateProfile) -> DeterministicFeatures:
    experience_years = compute_experience_years(profile)
    metric_count = _count_metrics(profile)

    return DeterministicFeatures(
        experience_years=experience_years,
        skill_count=len(profile.skills),
        project_count=len(profile.projects),
        certification_count=len(profile.certifications),
        achievement_count=len(profile.achievements),
        education_count=len(profile.education),
        metric_count=metric_count,
        has_projects=len(profile.projects) > 0,
        has_achievements=len(profile.achievements) > 0,
        has_metrics=metric_count > 0,
        has_summary=bool(profile.professional_summary and profile.professional_summary.strip()),
        has_contact_email=bool(profile.identity.email),
        has_contact_phone=bool(profile.identity.phone),
    )


def extract_semantic_features(profile: MergedCandidateProfile) -> tuple[SemanticFeatures, str]:
    settings = get_settings()
    model = settings.openai_feature_model
    user_payload = {
        "summary": profile.professional_summary,
        "skills": profile.skills,
        "experience": [item.model_dump(mode="json") for item in profile.experience],
        "projects": [item.model_dump(mode="json") for item in profile.projects],
        "achievements": [item.model_dump(mode="json") for item in profile.achievements],
    }

    raw = chat_json(
        model=model,
        system=_SEMANTIC_SYSTEM,
        user=json.dumps(user_payload),
    )
    try:
        payload = json.loads(raw)
        features = SemanticFeatures.model_validate(payload)
    except (json.JSONDecodeError, ValidationError) as exc:
        raise ProcessingError(
            "Semantic feature extraction failed validation",
            details={"reason": str(exc)},
        ) from exc

    return features, model


def extract_all_features(profile: MergedCandidateProfile) -> tuple[CandidateFeaturesData, str | None]:
    deterministic = extract_deterministic_features(profile)
    try:
        semantic, model_used = extract_semantic_features(profile)
    except ProcessingError:
        # Scoring can still run with neutral semantic signals if LLM is unavailable
        semantic = SemanticFeatures()
        model_used = None

    return CandidateFeaturesData(deterministic=deterministic, semantic=semantic), model_used


def _compute_experience_years(profile: MergedCandidateProfile) -> float:
    total_months = 0
    now = datetime.utcnow()
    for job in profile.experience:
        start = _parse_year_month(job.start_date)
        if start is None:
            continue
        if job.current or not job.end_date:
            end = now
        else:
            end = _parse_year_month(job.end_date) or now
        months = (end.year - start.year) * 12 + (end.month - start.month)
        total_months += max(months, 0)
    return round(total_months / 12.0, 1)


def _parse_year_month(value: str | None) -> datetime | None:
    if not value:
        return None
    value = value.strip()
    for fmt in ("%Y-%m", "%Y/%m", "%Y"):
        try:
            parsed = datetime.strptime(value[:7] if fmt != "%Y" else value[:4], fmt)
            return parsed
        except ValueError:
            continue
    return None


def _count_metrics(profile: MergedCandidateProfile) -> int:
    chunks: list[str] = []
    if profile.professional_summary:
        chunks.append(profile.professional_summary)
    for item in profile.experience:
        if item.description:
            chunks.append(item.description)
    for item in profile.achievements:
        if item.description:
            chunks.append(item.description)
        if item.title:
            chunks.append(item.title)
    for item in profile.projects:
        if item.description:
            chunks.append(item.description)

    count = 0
    for text in chunks:
        count += len(_METRIC_PATTERN.findall(text))
    return count
