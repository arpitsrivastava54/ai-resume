"""LLM #1 extraction contract — facts observed from the resume only.

Preferences and candidate_id are intentionally excluded; those are added in later steps.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class LocationData(BaseModel):
    city: str | None = None
    state: str | None = None
    country: str | None = None


class SocialLinksData(BaseModel):
    linkedin: str | None = None
    github: str | None = None
    portfolio: str | None = None


class IdentityData(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    location: LocationData | None = None
    social_links: SocialLinksData | None = None


class ExperienceItem(BaseModel):
    company: str | None = None
    title: str | None = None
    location: LocationData | None = None
    start_date: str | None = Field(default=None, description="YYYY-MM when known")
    end_date: str | None = None
    current: bool = False
    description: str | None = None


class ProjectItem(BaseModel):
    name: str | None = None
    description: str | None = None
    technologies: list[str] = Field(default_factory=list)


class EducationItem(BaseModel):
    institution: str | None = None
    degree: str | None = None
    field_of_study: str | None = None
    location: LocationData | None = None
    start_date: str | None = None
    end_date: str | None = None
    description: str | None = None


class AchievementItem(BaseModel):
    title: str | None = None
    description: str | None = None


class CertificationItem(BaseModel):
    name: str | None = None
    issuer: str | None = None
    issue_date: str | None = None
    expiry_date: str | None = None
    credential_id: str | None = None
    credential_url: str | None = None
    description: str | None = None


class StructuredResumeData(BaseModel):
    """Validated shape of LLM #1 JSON output."""

    identity: IdentityData = Field(default_factory=IdentityData)
    professional_summary: str | None = None
    experience: list[ExperienceItem] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    projects: list[ProjectItem] = Field(default_factory=list)
    education: list[EducationItem] = Field(default_factory=list)
    achievements: list[AchievementItem] = Field(default_factory=list)
    certifications: list[CertificationItem] = Field(default_factory=list)


class StructuredResumeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    resume_id: UUID
    data: StructuredResumeData
    model_used: str
    prompt_version: str
    schema_version: str
    created_at: datetime
    updated_at: datetime
