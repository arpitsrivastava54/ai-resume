from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ScoreDimension(BaseModel):
    name: str
    score: float = Field(ge=0.0, le=100.0)
    weight: float = Field(ge=0.0, le=1.0)
    weighted_score: float = Field(ge=0.0, le=100.0)
    evidence: list[str] = Field(default_factory=list)


class ResumeScoreBreakdown(BaseModel):
    skills: ScoreDimension
    experience: ScoreDimension
    projects: ScoreDimension
    achievements: ScoreDimension
    education: ScoreDimension
    ats_structure: ScoreDimension
    completeness: ScoreDimension


class ResumeScoreResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    candidate_id: UUID
    source_resume_id: UUID | None = None
    overall_score: float = Field(ge=0.0, le=100.0)
    breakdown: ResumeScoreBreakdown
    strengths: list[str] = Field(default_factory=list)
    weaknesses: list[str] = Field(default_factory=list)
    suggestions: list[str] = Field(default_factory=list)
    explanation: str | None = None
    scoring_config_version: str
    feature_version: str
    created_at: datetime
    updated_at: datetime


class ScoringConfigResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    version: str
    weights: dict[str, float]
    is_active: bool
    created_at: datetime
    updated_at: datetime
