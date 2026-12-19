from uuid import UUID

from fastapi import APIRouter

from app.core.dependencies import CurrentCandidate, DbSession
from app.db.sync_session import get_sync_db
from app.schemas.candidate import CandidatePreferencesUpdate, CandidateResponse
from app.schemas.candidate_profile import CandidateProfileResponse
from app.schemas.embeddings import CandidateEmbeddingResponse
from app.schemas.features import CandidateFeaturesResponse
from app.schemas.matching import MatchResultItem, MatchResultsResponse
from app.schemas.recommendations import RecommendationItem, RecommendationResult
from app.schemas.resume_score import ResumeScoreResponse
from app.services.candidate.candidate_service import CandidateService
from app.services.candidate.profile_service import CandidateProfileService
from app.services.recommendation.embedding_query_service import EmbeddingQueryService
from app.services.recommendation.match_query_service import MatchQueryService
from app.services.recommendation.recommendation_service import RecommendationService
from app.services.resume.score_pipeline import run_score_pipeline_sync
from app.services.resume.score_query_service import ScoreQueryService

router = APIRouter()


@router.get("/me", response_model=CandidateResponse)
async def get_me(current: CurrentCandidate) -> CandidateResponse:
    return CandidateResponse.model_validate(current)


@router.patch("/me", response_model=CandidateResponse)
async def update_me(
    payload: CandidatePreferencesUpdate,
    current: CurrentCandidate,
    db: DbSession,
) -> CandidateResponse:
    service = CandidateService(db)
    return await service.update_me(current.id, payload)


@router.get("/me/profile", response_model=CandidateProfileResponse)
async def get_my_profile(
    current: CurrentCandidate,
    db: DbSession,
) -> CandidateProfileResponse:
    service = CandidateProfileService(db)
    return await service.get_for_candidate(current.id)


@router.post("/me/profile/rebuild", response_model=CandidateProfileResponse)
async def rebuild_my_profile(
    current: CurrentCandidate,
    db: DbSession,
) -> CandidateProfileResponse:
    service = CandidateProfileService(db)
    return await service.rebuild(current.id)


@router.get("/me/features", response_model=CandidateFeaturesResponse)
async def get_my_features(
    current: CurrentCandidate,
    db: DbSession,
) -> CandidateFeaturesResponse:
    service = ScoreQueryService(db)
    return await service.get_features(current.id)


@router.get("/me/resume-score", response_model=ResumeScoreResponse)
async def get_my_resume_score(
    current: CurrentCandidate,
    db: DbSession,
) -> ResumeScoreResponse:
    service = ScoreQueryService(db)
    return await service.get_score(current.id)


@router.post("/me/resume-score/recompute", response_model=ResumeScoreResponse)
async def recompute_my_resume_score(
    current: CurrentCandidate,
) -> ResumeScoreResponse:
    with get_sync_db() as session:
        return run_score_pipeline_sync(session, current.id)


@router.get("/me/embeddings", response_model=CandidateEmbeddingResponse)
async def get_my_embeddings(
    current: CurrentCandidate,
    db: DbSession,
) -> CandidateEmbeddingResponse:
    service = EmbeddingQueryService(db)
    return await service.get_candidate_embedding(current.id)


@router.post("/me/embeddings/recompute", response_model=CandidateEmbeddingResponse)
async def recompute_my_embeddings(
    current: CurrentCandidate,
    db: DbSession,
) -> CandidateEmbeddingResponse:
    service = EmbeddingQueryService(db)
    return service.recompute_candidate(current.id)


@router.get("/me/matches", response_model=MatchResultsResponse)
async def get_my_matches(
    current: CurrentCandidate,
    db: DbSession,
) -> MatchResultsResponse:
    service = MatchQueryService(db)
    return await service.list_matches(current.id)


@router.post("/me/matches/recompute", response_model=MatchResultsResponse)
async def recompute_my_matches(
    current: CurrentCandidate,
    db: DbSession,
) -> MatchResultsResponse:
    service = MatchQueryService(db)
    return service.recompute(current.id)


@router.get("/me/matches/{job_id}", response_model=MatchResultItem)
async def get_my_match_for_job(
    job_id: UUID,
    current: CurrentCandidate,
    db: DbSession,
) -> MatchResultItem:
    service = MatchQueryService(db)
    return await service.get_match(current.id, job_id)


@router.get("/me/recommendations", response_model=RecommendationResult)
async def get_my_recommendations(
    current: CurrentCandidate,
    db: DbSession,
) -> RecommendationResult:
    service = RecommendationService(db)
    return await service.get_recommendations(current.id)


@router.post("/me/recommendations/recompute", response_model=RecommendationResult)
async def recompute_my_recommendations(
    current: CurrentCandidate,
    db: DbSession,
) -> RecommendationResult:
    service = RecommendationService(db)
    return service.recompute(current.id)


@router.get("/me/recommendations/{job_id}", response_model=RecommendationItem)
async def get_my_recommendation_for_job(
    job_id: UUID,
    current: CurrentCandidate,
    db: DbSession,
) -> RecommendationItem:
    service = RecommendationService(db)
    return await service.get_recommendation(current.id, job_id)
