"""Match pipeline + LLM #3 explanations → RecommendationResult contract."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.job_profile import JobProfile
from app.models.match_result import MatchResult
from app.repositories.match_repo import SyncMatchResultRepository
from app.schemas.job_profile import JobProfileData
from app.schemas.matching import MatchingFeatures
from app.schemas.recommendations import (
    RecommendationExplanation,
    RecommendationItem,
    RecommendationResult,
)
from app.services.recommendation.explanation_service import (
    EXPLANATION_PROMPT_VERSION,
    explain_job_match,
)
from app.services.recommendation.match_pipeline import run_match_pipeline_sync


def run_recommendation_pipeline_sync(
    session: Session,
    candidate_id: UUID,
    *,
    top_k: int | None = None,
    top_n: int | None = None,
) -> RecommendationResult:
    """Recompute matches, generate explanations, persist, return API contract."""
    match_response = run_match_pipeline_sync(
        session,
        candidate_id,
        top_k=top_k,
        top_n=top_n,
    )
    if match_response.total == 0:
        return RecommendationResult(candidate_id=candidate_id, recommendations=[])

    rows = SyncMatchResultRepository(session).list_for_candidate(
        candidate_id,
        limit=match_response.total,
    )
    job_meta = _job_titles(session, [row.job_id for row in rows])

    recommendations: list[RecommendationItem] = []

    for row in rows:
        features = MatchingFeatures.model_validate(row.features)
        title, company = job_meta.get(row.job_id, (None, None))
        explanation, model_used = explain_job_match(
            job_id=row.job_id,
            match_score=row.match_score,
            features=features,
            job_title=title,
            company=company,
        )

        row.explanation = explanation.model_dump(mode="json")
        row.explanation_model = model_used
        row.explanation_prompt_version = EXPLANATION_PROMPT_VERSION

        recommendations.append(
            RecommendationItem(
                job_id=row.job_id,
                rank=row.rank,
                match_score=row.match_score,
                matched_skills=features.skill_match.matched_skills,
                missing_required_skills=features.skill_match.missing_required_skills,
                explanation=explanation,
            )
        )

    session.flush()
    recommendations.sort(key=lambda item: item.rank)
    return RecommendationResult(
        candidate_id=candidate_id,
        recommendations=recommendations,
    )


def build_recommendation_result_from_rows(
    candidate_id: UUID,
    rows: list[MatchResult],
) -> RecommendationResult:
    """Map persisted matches into the RecommendationResult contract."""
    items: list[RecommendationItem] = []
    for row in rows:
        features = MatchingFeatures.model_validate(row.features)
        explanation = None
        if row.explanation:
            explanation = RecommendationExplanation.model_validate(row.explanation)
        items.append(
            RecommendationItem(
                job_id=row.job_id,
                rank=row.rank,
                match_score=row.match_score,
                matched_skills=features.skill_match.matched_skills,
                missing_required_skills=features.skill_match.missing_required_skills,
                explanation=explanation,
            )
        )
    items.sort(key=lambda item: item.rank)
    return RecommendationResult(candidate_id=candidate_id, recommendations=items)


def _job_titles(session: Session, job_ids: list[UUID]) -> dict[UUID, tuple[str | None, str | None]]:
    if not job_ids:
        return {}
    rows = session.execute(
        select(JobProfile.job_id, JobProfile.data).where(JobProfile.job_id.in_(job_ids))
    ).all()
    out: dict[UUID, tuple[str | None, str | None]] = {}
    for job_id, data in rows:
        try:
            profile = JobProfileData.model_validate(data)
            info = profile.job_information
            out[job_id] = (info.title, info.company)
        except Exception:
            out[job_id] = (None, None)
    return out
