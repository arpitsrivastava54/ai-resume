"""Matching feature + match result contracts (signals before LLM explanations)."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.resume_score import ScoreDimension


class SkillMatchSignals(BaseModel):
    required_coverage: float = Field(ge=0.0, le=1.0)
    preferred_coverage: float = Field(ge=0.0, le=1.0)
    matched_skills: list[str] = Field(default_factory=list)
    missing_required_skills: list[str] = Field(default_factory=list)
    related_skill_hits: list[str] = Field(default_factory=list)


class ExperienceMatchSignals(BaseModel):
    candidate_years: float = 0.0
    required_min_years: float | None = None
    score: float = Field(ge=0.0, le=1.0)


class SemanticMatchSignals(BaseModel):
    role_similarity: float = Field(ge=0.0, le=1.0, default=0.0)
    responsibility_similarity: float = Field(ge=0.0, le=1.0, default=0.0)
    profile_similarity: float = Field(ge=0.0, le=1.0, default=0.0)
    skills_similarity: float = Field(ge=0.0, le=1.0, default=0.0)
    domain_similarity: float = Field(ge=0.0, le=1.0, default=0.0)


class ConstraintMatchSignals(BaseModel):
    location_match: bool = True
    work_mode_match: bool = True
    employment_type_match: bool = True


class MatchingFeatures(BaseModel):
    """Per candidate↔job signals — not the final score."""

    candidate_id: UUID
    job_id: UUID
    skill_match: SkillMatchSignals
    experience_match: ExperienceMatchSignals
    semantic_signals: SemanticMatchSignals
    constraint_signals: ConstraintMatchSignals


class MatchScoreBreakdown(BaseModel):
    required_skill_match: ScoreDimension
    experience_match: ScoreDimension
    role_compatibility: ScoreDimension
    responsibility_relevance: ScoreDimension
    domain_compatibility: ScoreDimension
    location_work_mode: ScoreDimension


class MatchResultItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    candidate_id: UUID
    job_id: UUID
    match_score: float = Field(ge=0.0, le=100.0)
    rank: int
    features: MatchingFeatures
    breakdown: MatchScoreBreakdown
    scoring_config_version: str
    retrieval_distance: float | None = None
    created_at: datetime
    updated_at: datetime


class MatchResultsResponse(BaseModel):
    candidate_id: UUID
    total: int
    matches: list[MatchResultItem]
