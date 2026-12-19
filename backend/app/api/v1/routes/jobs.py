from uuid import UUID

from fastapi import APIRouter, status

from app.core.dependencies import CurrentCandidate, DbSession
from app.schemas.embeddings import JobEmbeddingResponse
from app.schemas.job import JobCreateRequest, JobListResponse, JobResponse
from app.schemas.job_profile import JobProfileResponse
from app.services.job.job_service import JobService
from app.services.recommendation.embedding_query_service import EmbeddingQueryService

router = APIRouter()


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
async def create_job(
    payload: JobCreateRequest,
    current: CurrentCandidate,
    db: DbSession,
) -> JobResponse:
    service = JobService(db)
    return await service.create(created_by=current.id, payload=payload)


@router.get("", response_model=JobListResponse)
async def list_my_jobs(
    current: CurrentCandidate,
    db: DbSession,
) -> JobListResponse:
    service = JobService(db)
    return await service.list_mine(current.id)


@router.get("/ready", response_model=JobListResponse)
async def list_ready_jobs(
    current: CurrentCandidate,
    db: DbSession,
) -> JobListResponse:
    service = JobService(db)
    return await service.list_ready()


@router.get("/{job_id}", response_model=JobResponse)
async def get_job(
    job_id: UUID,
    current: CurrentCandidate,
    db: DbSession,
) -> JobResponse:
    service = JobService(db)
    return await service.get(job_id)


@router.get("/{job_id}/profile", response_model=JobProfileResponse)
async def get_job_profile(
    job_id: UUID,
    current: CurrentCandidate,
    db: DbSession,
) -> JobProfileResponse:
    service = JobService(db)
    return await service.get_profile(job_id)


@router.post("/{job_id}/reprocess", response_model=JobResponse)
async def reprocess_job(
    job_id: UUID,
    current: CurrentCandidate,
    db: DbSession,
) -> JobResponse:
    service = JobService(db)
    return await service.reprocess(job_id, current.id)


@router.get("/{job_id}/embeddings", response_model=JobEmbeddingResponse)
async def get_job_embeddings(
    job_id: UUID,
    current: CurrentCandidate,
    db: DbSession,
) -> JobEmbeddingResponse:
    service = EmbeddingQueryService(db)
    return await service.get_job_embedding(job_id)


@router.post("/{job_id}/embeddings/recompute", response_model=JobEmbeddingResponse)
async def recompute_job_embeddings(
    job_id: UUID,
    current: CurrentCandidate,
    db: DbSession,
) -> JobEmbeddingResponse:
    service = EmbeddingQueryService(db)
    return service.recompute_job(job_id)
