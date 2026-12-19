from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import NotFoundError
from app.db.sync_session import get_sync_db
from app.repositories.match_repo import MatchResultRepository
from app.schemas.matching import (
    MatchResultItem,
    MatchResultsResponse,
    MatchScoreBreakdown,
    MatchingFeatures,
)
from app.services.recommendation.match_pipeline import run_match_pipeline_sync


class MatchQueryService:
    def __init__(self, session: AsyncSession) -> None:
        self.repo = MatchResultRepository(session)

    async def list_matches(self, candidate_id: UUID) -> MatchResultsResponse:
        settings = get_settings()
        rows = await self.repo.list_for_candidate(
            candidate_id,
            limit=settings.recommendation_top_n,
        )
        return MatchResultsResponse(
            candidate_id=candidate_id,
            total=len(rows),
            matches=[_to_item(row) for row in rows],
        )

    async def get_match(self, candidate_id: UUID, job_id: UUID) -> MatchResultItem:
        row = await self.repo.get_for_pair(candidate_id, job_id)
        if row is None:
            raise NotFoundError("Match result not found — recompute matches first")
        return _to_item(row)

    def recompute(self, candidate_id: UUID) -> MatchResultsResponse:
        with get_sync_db() as session:
            return run_match_pipeline_sync(session, candidate_id)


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
