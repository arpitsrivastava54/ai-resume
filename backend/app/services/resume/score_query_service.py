from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.repositories.features_repo import CandidateFeaturesRepository
from app.repositories.resume_score_repo import ResumeScoreRepository
from app.schemas.features import CandidateFeaturesData, CandidateFeaturesResponse
from app.schemas.resume_score import ResumeScoreBreakdown, ResumeScoreResponse


class ScoreQueryService:
    def __init__(self, session: AsyncSession) -> None:
        self.features_repo = CandidateFeaturesRepository(session)
        self.score_repo = ResumeScoreRepository(session)

    async def get_features(self, candidate_id: UUID) -> CandidateFeaturesResponse:
        row = await self.features_repo.get_by_candidate_id(candidate_id)
        if row is None:
            raise NotFoundError("Candidate features not available yet")
        return CandidateFeaturesResponse(
            id=row.id,
            candidate_id=row.candidate_id,
            source_resume_id=row.source_resume_id,
            features=CandidateFeaturesData.model_validate(row.features),
            feature_version=row.feature_version,
            model_used=row.model_used,
            created_at=row.created_at,
            updated_at=row.updated_at,
        )

    async def get_score(self, candidate_id: UUID) -> ResumeScoreResponse:
        row = await self.score_repo.get_by_candidate_id(candidate_id)
        if row is None:
            raise NotFoundError("Resume score not available yet")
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
