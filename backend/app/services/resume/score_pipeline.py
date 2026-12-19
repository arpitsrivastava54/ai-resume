"""Orchestrates feature extraction + scoring + optional explanation for one candidate."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.candidate_profile import CandidateProfile
from app.repositories.features_repo import SyncCandidateFeaturesRepository
from app.repositories.resume_score_repo import (
    SyncResumeScoreRepository,
    SyncScoringConfigRepository,
)
from app.schemas.candidate_profile import MergedCandidateProfile
from app.schemas.resume_score import ResumeScoreBreakdown, ResumeScoreResponse
from app.services.resume.feature_service import FEATURE_VERSION, extract_all_features
from app.services.resume.score_explanation_service import explain_resume_score
from app.services.resume.scoring_service import (
    DEFAULT_WEIGHTS,
    SCORING_CONFIG_VERSION,
    score_resume,
)


def run_score_pipeline_sync(session: Session, candidate_id: UUID) -> ResumeScoreResponse:
    profile_row = session.execute(
        select(CandidateProfile).where(CandidateProfile.candidate_id == candidate_id)
    ).scalar_one_or_none()
    if profile_row is None:
        raise NotFoundError("Candidate profile not available yet")

    profile = MergedCandidateProfile.model_validate(profile_row.profile)
    features_data, model_used = extract_all_features(profile)

    SyncCandidateFeaturesRepository(session).upsert(
        candidate_id=candidate_id,
        source_resume_id=profile_row.source_resume_id,
        features=features_data.model_dump(mode="json"),
        feature_version=FEATURE_VERSION,
        model_used=model_used,
    )

    config = SyncScoringConfigRepository(session).ensure_default(
        version=SCORING_CONFIG_VERSION,
        weights=DEFAULT_WEIGHTS,
    )
    result = score_resume(features_data, weights=config.weights)

    explanation: str | None = None
    suggestions = list(result.suggestions)
    try:
        explanation, llm_suggestions = explain_resume_score(
            overall_score=result.overall_score,
            strengths=result.strengths,
            weaknesses=result.weaknesses,
            breakdown=result.breakdown.model_dump(mode="json"),
        )
        for tip in llm_suggestions:
            if tip not in suggestions:
                suggestions.append(tip)
        suggestions = suggestions[:7]
    except Exception:
        explanation = None

    row = SyncResumeScoreRepository(session).upsert(
        candidate_id=candidate_id,
        source_resume_id=profile_row.source_resume_id,
        overall_score=result.overall_score,
        breakdown=result.breakdown.model_dump(mode="json"),
        strengths=result.strengths,
        weaknesses=result.weaknesses,
        suggestions=suggestions,
        explanation=explanation,
        scoring_config_version=config.version,
        feature_version=FEATURE_VERSION,
    )

    return ResumeScoreResponse(
        id=row.id,
        candidate_id=row.candidate_id,
        source_resume_id=row.source_resume_id,
        overall_score=row.overall_score,
        breakdown=ResumeScoreBreakdown.model_validate(row.breakdown),
        strengths=list(row.strengths or []),
        weaknesses=list(row.weaknesses or []),
        suggestions=list(row.suggestions or []),
        explanation=row.explanation,
        scoring_config_version=row.scoring_config_version,
        feature_version=row.feature_version,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )
