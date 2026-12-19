from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class DeterministicFeatures(BaseModel):
    experience_years: float = 0.0
    skill_count: int = 0
    project_count: int = 0
    certification_count: int = 0
    achievement_count: int = 0
    education_count: int = 0
    metric_count: int = 0
    has_projects: bool = False
    has_achievements: bool = False
    has_metrics: bool = False
    has_summary: bool = False
    has_contact_email: bool = False
    has_contact_phone: bool = False


class SemanticFeatures(BaseModel):
    technical_depth: float = Field(ge=0.0, le=1.0, default=0.0)
    impact_strength: float = Field(ge=0.0, le=1.0, default=0.0)
    specificity: float = Field(ge=0.0, le=1.0, default=0.0)
    leadership_signal: float = Field(ge=0.0, le=1.0, default=0.0)


class CandidateFeaturesData(BaseModel):
    deterministic: DeterministicFeatures
    semantic: SemanticFeatures


class CandidateFeaturesResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    candidate_id: UUID
    source_resume_id: UUID | None = None
    features: CandidateFeaturesData
    feature_version: str
    model_used: str | None = None
    created_at: datetime
    updated_at: datetime
