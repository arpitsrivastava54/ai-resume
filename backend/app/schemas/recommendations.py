"""Recommendation Result contract — ranked jobs + evidence-grounded explanations."""

from uuid import UUID

from pydantic import BaseModel, Field


class RecommendationExplanation(BaseModel):
    summary: str
    strengths: list[str] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)
    suggestions: list[str] = Field(default_factory=list)


class RecommendationItem(BaseModel):
    job_id: UUID
    rank: int
    match_score: float = Field(ge=0.0, le=100.0)
    matched_skills: list[str] = Field(default_factory=list)
    missing_required_skills: list[str] = Field(default_factory=list)
    explanation: RecommendationExplanation | None = None


class RecommendationResult(BaseModel):
    candidate_id: UUID
    recommendations: list[RecommendationItem] = Field(default_factory=list)
