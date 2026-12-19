from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import NotFoundError
from app.db.sync_session import get_sync_db
from app.repositories.match_repo import MatchResultRepository
from app.schemas.recommendations import RecommendationItem, RecommendationResult
from app.services.recommendation.recommendation_pipeline import (
    build_recommendation_result_from_rows,
    run_recommendation_pipeline_sync,
)


class RecommendationService:
    def __init__(self, session: AsyncSession) -> None:
        self.repo = MatchResultRepository(session)

    async def get_recommendations(self, candidate_id: UUID) -> RecommendationResult:
        settings = get_settings()
        rows = await self.repo.list_for_candidate(
            candidate_id,
            limit=settings.recommendation_top_n,
        )
        return build_recommendation_result_from_rows(candidate_id, rows)

    async def get_recommendation(
        self,
        candidate_id: UUID,
        job_id: UUID,
    ) -> RecommendationItem:
        row = await self.repo.get_for_pair(candidate_id, job_id)
        if row is None:
            raise NotFoundError("Recommendation not found — recompute recommendations first")
        result = build_recommendation_result_from_rows(candidate_id, [row])
        return result.recommendations[0]

    def recompute(self, candidate_id: UUID) -> RecommendationResult:
        with get_sync_db() as session:
            return run_recommendation_pipeline_sync(session, candidate_id)
