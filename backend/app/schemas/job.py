from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

from app.enums import JobSource, JobStatus
from app.schemas.job_profile import JobProfileData, JobProfileResponse
from app.schemas.structured_resume import LocationData


class SalaryRange(BaseModel):
    min: int | None = None
    max: int | None = None
    currency: str | None = None
    period: str | None = None


class JobCreateRequest(BaseModel):
    raw_description: str = Field(min_length=40)
    title_hint: str | None = Field(default=None, max_length=255)
    company_hint: str | None = Field(default=None, max_length=255)
    source: JobSource = JobSource.USER_PASTE
    source_job_id: str | None = Field(default=None, max_length=255)
    job_url: HttpUrl | str | None = None


class JobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_by: UUID | None = None
    raw_description: str
    title_hint: str | None = None
    company_hint: str | None = None
    source: JobSource
    source_job_id: str | None = None
    job_url: str | None = None
    status: JobStatus
    error_message: str | None = None
    profile: JobProfileResponse | None = None
    created_at: datetime
    updated_at: datetime


class JobListResponse(BaseModel):
    items: list[JobResponse]
    total: int = Field(ge=0)


class JobSummary(BaseModel):
    """Lightweight list item once profile is ready."""

    id: UUID
    status: JobStatus
    title: str | None = None
    company: str | None = None
    location: LocationData | None = None
    work_mode: str | None = None
    required_skills: list[str] = Field(default_factory=list)
    created_at: datetime
