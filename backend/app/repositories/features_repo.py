from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session

from app.models.candidate_features import CandidateFeatures
from app.repositories.base_repo import BaseRepository


class CandidateFeaturesRepository(BaseRepository[CandidateFeatures]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, CandidateFeatures)

    async def get_by_candidate_id(self, candidate_id: UUID) -> CandidateFeatures | None:
        result = await self.session.execute(
            select(CandidateFeatures).where(CandidateFeatures.candidate_id == candidate_id)
        )
        return result.scalar_one_or_none()


class SyncCandidateFeaturesRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_candidate_id(self, candidate_id: UUID) -> CandidateFeatures | None:
        return self.session.execute(
            select(CandidateFeatures).where(CandidateFeatures.candidate_id == candidate_id)
        ).scalar_one_or_none()

    def upsert(
        self,
        *,
        candidate_id: UUID,
        source_resume_id: UUID | None,
        features: dict,
        feature_version: str,
        model_used: str | None,
    ) -> CandidateFeatures:
        existing = self.get_by_candidate_id(candidate_id)
        if existing is None:
            row = CandidateFeatures(
                candidate_id=candidate_id,
                source_resume_id=source_resume_id,
                features=features,
                feature_version=feature_version,
                model_used=model_used,
            )
            self.session.add(row)
            self.session.flush()
            self.session.refresh(row)
            return row

        existing.source_resume_id = source_resume_id
        existing.features = features
        existing.feature_version = feature_version
        existing.model_used = model_used
        self.session.flush()
        self.session.refresh(existing)
        return existing
