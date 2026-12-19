"""Candidate Profile contract — observed resume facts + user preferences.

`profile` is the merged shape consumed by scoring/matching (Step 8+).
`observed` and `provided_by_user` stay separate so we never confuse sources.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.structured_resume import (
    AchievementItem,
    CertificationItem,
    EducationItem,
    ExperienceItem,
    IdentityData,
    LocationData,
    ProjectItem,
)


class SalaryExpectation(BaseModel):
    min: int | None = None
    max: int | None = None
    currency: str | None = None
    period: str | None = None


class UserPreferencesData(BaseModel):
    preferred_roles: list[str] = Field(default_factory=list)
    preferred_locations: list[LocationData] = Field(default_factory=list)
    remote_preference: str | None = None
    employment_types: list[str] = Field(default_factory=list)
    salary_expectation: SalaryExpectation | None = None
    preferred_domains: list[str] = Field(default_factory=list)
    experience_level: str | None = None
    bio: str | None = None


class ObservedProfileData(BaseModel):
    """Facts taken only from the normalized resume."""

    identity: IdentityData = Field(default_factory=IdentityData)
    professional_summary: str | None = None
    experience: list[ExperienceItem] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    projects: list[ProjectItem] = Field(default_factory=list)
    education: list[EducationItem] = Field(default_factory=list)
    achievements: list[AchievementItem] = Field(default_factory=list)
    certifications: list[CertificationItem] = Field(default_factory=list)
    unresolved_skills: list[str] = Field(default_factory=list)


class MergedCandidateProfile(BaseModel):
    """Full contract used by downstream engines."""

    candidate_id: UUID
    source_resume_id: UUID | None = None
    identity: IdentityData = Field(default_factory=IdentityData)
    professional_summary: str | None = None
    experience: list[ExperienceItem] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    projects: list[ProjectItem] = Field(default_factory=list)
    education: list[EducationItem] = Field(default_factory=list)
    achievements: list[AchievementItem] = Field(default_factory=list)
    certifications: list[CertificationItem] = Field(default_factory=list)
    preferences: UserPreferencesData = Field(default_factory=UserPreferencesData)


class CandidateProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    candidate_id: UUID
    source_resume_id: UUID | None = None
    observed: ObservedProfileData
    provided_by_user: UserPreferencesData
    profile: MergedCandidateProfile
    profile_version: str
    created_at: datetime
    updated_at: datetime
