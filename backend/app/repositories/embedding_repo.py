from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session

from app.models.embeddings import CandidateEmbedding, JobEmbedding


class EmbeddingQueryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_candidate_embedding(self, candidate_id: UUID) -> CandidateEmbedding | None:
        result = await self.session.execute(
            select(CandidateEmbedding).where(CandidateEmbedding.candidate_id == candidate_id)
        )
        return result.scalar_one_or_none()

    async def get_job_embedding(self, job_id: UUID) -> JobEmbedding | None:
        result = await self.session.execute(
            select(JobEmbedding).where(JobEmbedding.job_id == job_id)
        )
        return result.scalar_one_or_none()


class SyncEmbeddingRepository:
    """Helpers used by retrieval (Step 11) — cosine distance on profile/job vectors."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_candidate_embedding(self, candidate_id: UUID) -> CandidateEmbedding | None:
        return self.session.execute(
            select(CandidateEmbedding).where(CandidateEmbedding.candidate_id == candidate_id)
        ).scalar_one_or_none()

    def get_job_embedding(self, job_id: UUID) -> JobEmbedding | None:
        return self.session.execute(
            select(JobEmbedding).where(JobEmbedding.job_id == job_id)
        ).scalar_one_or_none()

    def get_job_embeddings_for(self, job_ids: list[UUID]) -> dict[UUID, JobEmbedding]:
        if not job_ids:
            return {}
        rows = self.session.execute(
            select(JobEmbedding).where(JobEmbedding.job_id.in_(job_ids))
        ).scalars().all()
        return {row.job_id: row for row in rows}

    def retrieve_jobs_by_profile_similarity(
        self,
        candidate_id: UUID,
        *,
        top_k: int = 500,
        job_ids: list[UUID] | None = None,
    ) -> list[tuple[UUID, float, float]]:
        """Return (job_id, profile_distance, skills_distance) ascending by profile distance.

        Lower cosine distance = more similar. Optional job_ids restricts the search set
        after hard filters.
        """
        candidate = self.get_candidate_embedding(candidate_id)
        if candidate is None:
            return []

        profile_distance = JobEmbedding.job_embedding.cosine_distance(
            candidate.profile_embedding
        )
        skills_distance = JobEmbedding.skills_embedding.cosine_distance(
            candidate.skills_embedding
        )
        stmt = select(
            JobEmbedding.job_id,
            profile_distance.label("profile_distance"),
            skills_distance.label("skills_distance"),
        )
        if job_ids is not None:
            if not job_ids:
                return []
            stmt = stmt.where(JobEmbedding.job_id.in_(job_ids))

        rows = self.session.execute(
            stmt.order_by(profile_distance).limit(top_k)
        ).all()
        return [
            (row.job_id, float(row.profile_distance), float(row.skills_distance))
            for row in rows
        ]
