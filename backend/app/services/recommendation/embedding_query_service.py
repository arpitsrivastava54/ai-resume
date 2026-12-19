from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.db.sync_session import get_sync_db
from app.repositories.embedding_repo import EmbeddingQueryRepository
from app.schemas.embeddings import CandidateEmbeddingResponse, JobEmbeddingResponse
from app.services.recommendation.embedding_service import (
    upsert_candidate_embeddings,
    upsert_job_embeddings,
)


class EmbeddingQueryService:
    def __init__(self, session: AsyncSession) -> None:
        self.repo = EmbeddingQueryRepository(session)

    async def get_candidate_embedding(self, candidate_id: UUID) -> CandidateEmbeddingResponse:
        row = await self.repo.get_candidate_embedding(candidate_id)
        if row is None:
            raise NotFoundError("Candidate embeddings not available yet")
        return CandidateEmbeddingResponse(
            id=row.id,
            candidate_id=row.candidate_id,
            source_resume_id=row.source_resume_id,
            profile_text=row.profile_text,
            skills_text=row.skills_text,
            content_hash=row.content_hash,
            model_used=row.model_used,
            dimensions=row.dimensions,
            created_at=row.created_at,
            updated_at=row.updated_at,
        )

    async def get_job_embedding(self, job_id: UUID) -> JobEmbeddingResponse:
        row = await self.repo.get_job_embedding(job_id)
        if row is None:
            raise NotFoundError("Job embeddings not available yet")
        return JobEmbeddingResponse(
            id=row.id,
            job_id=row.job_id,
            job_text=row.job_text,
            skills_text=row.skills_text,
            content_hash=row.content_hash,
            model_used=row.model_used,
            dimensions=row.dimensions,
            created_at=row.created_at,
            updated_at=row.updated_at,
        )

    def recompute_candidate(self, candidate_id: UUID) -> CandidateEmbeddingResponse:
        with get_sync_db() as session:
            row = upsert_candidate_embeddings(session, candidate_id)
            return CandidateEmbeddingResponse(
                id=row.id,
                candidate_id=row.candidate_id,
                source_resume_id=row.source_resume_id,
                profile_text=row.profile_text,
                skills_text=row.skills_text,
                content_hash=row.content_hash,
                model_used=row.model_used,
                dimensions=row.dimensions,
                created_at=row.created_at,
                updated_at=row.updated_at,
            )

    def recompute_job(self, job_id: UUID) -> JobEmbeddingResponse:
        with get_sync_db() as session:
            row = upsert_job_embeddings(session, job_id)
            return JobEmbeddingResponse(
                id=row.id,
                job_id=row.job_id,
                job_text=row.job_text,
                skills_text=row.skills_text,
                content_hash=row.content_hash,
                model_used=row.model_used,
                dimensions=row.dimensions,
                created_at=row.created_at,
                updated_at=row.updated_at,
            )
