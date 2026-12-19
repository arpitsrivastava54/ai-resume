from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session

from app.models.match_result import MatchResult
from app.repositories.base_repo import BaseRepository


class MatchResultRepository(BaseRepository[MatchResult]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, MatchResult)

    async def list_for_candidate(
        self,
        candidate_id: UUID,
        *,
        limit: int = 50,
    ) -> list[MatchResult]:
        result = await self.session.execute(
            select(MatchResult)
            .where(MatchResult.candidate_id == candidate_id)
            .order_by(MatchResult.rank.asc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_for_pair(
        self,
        candidate_id: UUID,
        job_id: UUID,
    ) -> MatchResult | None:
        result = await self.session.execute(
            select(MatchResult).where(
                MatchResult.candidate_id == candidate_id,
                MatchResult.job_id == job_id,
            )
        )
        return result.scalar_one_or_none()


class SyncMatchResultRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def delete_for_candidate(self, candidate_id: UUID) -> None:
        self.session.execute(
            delete(MatchResult).where(MatchResult.candidate_id == candidate_id)
        )

    def replace_all(
        self,
        candidate_id: UUID,
        rows: list[dict],
    ) -> list[MatchResult]:
        """Replace all matches for a candidate in one recompute pass."""
        self.delete_for_candidate(candidate_id)
        created: list[MatchResult] = []
        for payload in rows:
            row = MatchResult(
                candidate_id=candidate_id,
                job_id=payload["job_id"],
                match_score=payload["match_score"],
                rank=payload["rank"],
                features=payload["features"],
                breakdown=payload["breakdown"],
                scoring_config_version=payload["scoring_config_version"],
                retrieval_distance=payload.get("retrieval_distance"),
                explanation=payload.get("explanation"),
                explanation_model=payload.get("explanation_model"),
                explanation_prompt_version=payload.get("explanation_prompt_version"),
            )
            self.session.add(row)
            created.append(row)
        self.session.flush()
        for row in created:
            self.session.refresh(row)
        return created

    def list_for_candidate(self, candidate_id: UUID, *, limit: int = 50) -> list[MatchResult]:
        return list(
            self.session.execute(
                select(MatchResult)
                .where(MatchResult.candidate_id == candidate_id)
                .order_by(MatchResult.rank.asc())
                .limit(limit)
            ).scalars().all()
        )
