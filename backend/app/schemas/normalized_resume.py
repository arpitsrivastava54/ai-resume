from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.enums import SkillMatchType
from app.schemas.structured_resume import StructuredResumeData


class SkillResolution(BaseModel):
    original: str
    canonical_name: str | None = None
    skill_id: UUID | None = None
    match_type: SkillMatchType
    confidence: float = Field(ge=0.0, le=1.0)


class NormalizedResumeData(StructuredResumeData):
    """Same shape as structured resume, but skills/technologies are canonical names."""


class NormalizedResumeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    resume_id: UUID
    data: NormalizedResumeData
    skill_resolutions: list[SkillResolution]
    unresolved_skills: list[str]
    normalization_version: str
    created_at: datetime
    updated_at: datetime
