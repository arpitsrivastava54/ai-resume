"""Canonicalize extracted resume skills via shared skill resolver."""

from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.schemas.normalized_resume import NormalizedResumeData, SkillResolution
from app.schemas.structured_resume import StructuredResumeData
from app.services.shared.skill_resolver import SkillResolver

NORMALIZATION_VERSION = "1.0.0"


@dataclass(frozen=True)
class NormalizationResult:
    data: NormalizedResumeData
    skill_resolutions: list[SkillResolution]
    unresolved_skills: list[str]
    normalization_version: str = NORMALIZATION_VERSION


def normalize_structured_resume(
    session: Session,
    structured: StructuredResumeData,
    *,
    create_missing_skills: bool = False,
) -> NormalizationResult:
    resolver = SkillResolver(session, create_missing=create_missing_skills)

    canonical_skills, resolutions, unresolved = resolver.resolve_list(structured.skills)

    projects = []
    for project in structured.projects:
        tech_names, tech_resolutions, tech_unresolved = resolver.resolve_list(
            project.technologies
        )
        resolutions.extend(tech_resolutions)
        unresolved.extend(tech_unresolved)
        projects.append(project.model_copy(update={"technologies": tech_names}))

    unresolved_unique = list(dict.fromkeys(unresolved))
    payload = structured.model_dump(mode="json")
    payload["skills"] = canonical_skills
    payload["projects"] = [p.model_dump(mode="json") for p in projects]

    return NormalizationResult(
        data=NormalizedResumeData.model_validate(payload),
        skill_resolutions=resolutions,
        unresolved_skills=unresolved_unique,
    )
