"""Orchestrates retrieval → matching features → scoring → ranking → persistence."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import NotFoundError
from app.models.candidate_profile import CandidateProfile
from app.models.job_profile import JobProfile
from app.repositories.embedding_repo import SyncEmbeddingRepository
from app.repositories.match_repo import SyncMatchResultRepository
from app.repositories.resume_score_repo import SyncScoringConfigRepository
from app.schemas.candidate_profile import MergedCandidateProfile
from app.schemas.job_profile import JobProfileData
from app.schemas.matching import (
    MatchResultItem,
    MatchResultsResponse,
    MatchScoreBreakdown,
    MatchingFeatures,
)
from app.services.recommendation.match_scoring_service import (
    DEFAULT_MATCH_WEIGHTS,
    MATCH_SCORING_CONFIG_VERSION,
    score_match,
)
from app.services.recommendation.matching_service import compute_matching_features
from app.services.recommendation.ranking_service import ScoredMatchInput, rank_matches
from app.services.recommendation.retrieval_service import retrieve_candidate_jobs


def run_match_pipeline_sync(
    session: Session,
    candidate_id: UUID,
    *,
    top_k: int | None = None,
    top_n: int | None = None,
) -> MatchResultsResponse:
    profile_row = session.execute(
        select(CandidateProfile).where(CandidateProfile.candidate_id == candidate_id)
    ).scalar_one_or_none()
    if profile_row is None:
        raise NotFoundError("Candidate profile not available yet")

    profile = MergedCandidateProfile.model_validate(profile_row.profile)
    settings = get_settings()
    limit_n = top_n if top_n is not None else settings.recommendation_top_n

    retrieved = retrieve_candidate_jobs(
        session,
        candidate_id,
        profile,
        top_k=top_k,
    )
    if not retrieved:
        SyncMatchResultRepository(session).replace_all(candidate_id, [])
        return MatchResultsResponse(candidate_id=candidate_id, total=0, matches=[])

    job_ids = [item.job_id for item in retrieved]
    job_profiles = {
        row.job_id: row
        for row in session.execute(
            select(JobProfile).where(JobProfile.job_id.in_(job_ids))
        ).scalars().all()
    }

    emb_repo = SyncEmbeddingRepository(session)
    candidate_embedding = emb_repo.get_candidate_embedding(candidate_id)
    job_embeddings = emb_repo.get_job_embeddings_for(job_ids)

    config = SyncScoringConfigRepository(session).get_or_create(
        version=MATCH_SCORING_CONFIG_VERSION,
        weights=DEFAULT_MATCH_WEIGHTS,
        name="Default Match Scoring",
    )

    scored: list[ScoredMatchInput] = []
    for item in retrieved:
        job_row = job_profiles.get(item.job_id)
        if job_row is None:
            continue
        try:
            job_data = JobProfileData.model_validate(job_row.data)
        except Exception:
            continue

        features = compute_matching_features(
            session,
            candidate_id=candidate_id,
            job_id=item.job_id,
            candidate=profile,
            job=job_data,
            candidate_embedding=candidate_embedding,
            job_embedding=job_embeddings.get(item.job_id),
            profile_distance=item.profile_distance,
            skills_distance=item.skills_distance,
        )
        result = score_match(features, weights=config.weights)
        scored.append(
            ScoredMatchInput(
                job_id=item.job_id,
                match_score=result.match_score,
                features=features,
                breakdown=result.breakdown,
                retrieval_distance=item.profile_distance,
                scoring_config_version=config.version,
            )
        )

    ranked = rank_matches(scored, top_n=limit_n)

    persist_rows = [
        {
            "job_id": m.job_id,
            "match_score": m.match_score,
            "rank": m.rank,
            "features": m.features.model_dump(mode="json"),
            "breakdown": m.breakdown.model_dump(mode="json"),
            "scoring_config_version": m.scoring_config_version,
            "retrieval_distance": m.retrieval_distance,
        }
        for m in ranked
    ]
    saved = SyncMatchResultRepository(session).replace_all(candidate_id, persist_rows)

    return MatchResultsResponse(
        candidate_id=candidate_id,
        total=len(saved),
        matches=[_to_item(row) for row in saved],
    )


def _to_item(row) -> MatchResultItem:
    return MatchResultItem(
        id=row.id,
        candidate_id=row.candidate_id,
        job_id=row.job_id,
        match_score=row.match_score,
        rank=row.rank,
        features=MatchingFeatures.model_validate(row.features),
        breakdown=MatchScoreBreakdown.model_validate(row.breakdown),
        scoring_config_version=row.scoring_config_version,
        retrieval_distance=row.retrieval_distance,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )
