from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.normalized_resume import SkillResolution
from app.schemas.structured_resume import LocationData


class SalaryRangeData(BaseModel):
    min: int | None = None
    max: int | None = None
    currency: str | None = None
    period: str | None = None


class ExperienceRequirement(BaseModel):
    min_years: float | None = None
    max_years: float | None = None


class EducationRequirement(BaseModel):
    degree: str | None = None
    field_of_study: str | None = None


class JobInformation(BaseModel):
    title: str | None = None
    company: str | None = None
    description: str | None = None
    employment_type: str | None = None
    work_mode: str | None = None
    location: LocationData | None = None
    salary_range: SalaryRangeData | None = None


class ProfessionalRequirements(BaseModel):
    experience: ExperienceRequirement = Field(default_factory=ExperienceRequirement)
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    education: list[EducationRequirement] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)


class JobMetadata(BaseModel):
    source: str | None = None
    source_job_id: str | None = None
    job_url: str | None = None
    posted_date: str | None = None
    expiry_date: str | None = None


class JobProfileData(BaseModel):
    """Canonical Job Profile contract (job_id filled when returning)."""

    job_information: JobInformation = Field(default_factory=JobInformation)
    professional_requirements: ProfessionalRequirements = Field(
        default_factory=ProfessionalRequirements
    )
    responsibilities: list[str] = Field(default_factory=list)
    domains: list[str] = Field(default_factory=list)
    metadata: JobMetadata = Field(default_factory=JobMetadata)


class JobProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    job_id: UUID
    data: JobProfileData
    skill_resolutions: list[SkillResolution] = Field(default_factory=list)
    unresolved_skills: list[str] = Field(default_factory=list)
    model_used: str
    prompt_version: str
    schema_version: str
    normalization_version: str
    created_at: datetime
    updated_at: datetime
