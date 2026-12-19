"""Normalize job skill lists using the shared skill resolver (DRY with resumes)."""

from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.schemas.job_profile import JobProfileData
from app.schemas.normalized_resume import SkillResolution
from app.services.shared.skill_resolver import SkillResolver

NORMALIZATION_VERSION = "1.0.0"


@dataclass(frozen=True)
class JobNormalizationResult:
    data: JobProfileData
    skill_resolutions: list[SkillResolution]
    unresolved_skills: list[str]
    normalization_version: str = NORMALIZATION_VERSION


def normalize_job_profile(
    session: Session,
    profile: JobProfileData,
    *,
    create_missing_skills: bool = False,
) -> JobNormalizationResult:
    resolver = SkillResolver(session, create_missing=create_missing_skills)
    reqs = profile.professional_requirements

    required, req_resolutions, req_unresolved = resolver.resolve_list(reqs.required_skills)
    preferred, pref_resolutions, pref_unresolved = resolver.resolve_list(reqs.preferred_skills)

    updated = profile.model_copy(deep=True)
    updated.professional_requirements.required_skills = required
    updated.professional_requirements.preferred_skills = preferred

    return JobNormalizationResult(
        data=updated,
        skill_resolutions=req_resolutions + pref_resolutions,
        unresolved_skills=list(dict.fromkeys(req_unresolved + pref_unresolved)),
    )
