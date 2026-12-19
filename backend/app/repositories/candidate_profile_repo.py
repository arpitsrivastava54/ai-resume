from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session

from app.models.candidate_profile import CandidateProfile
from app.repositories.base_repo import BaseRepository


class CandidateProfileRepository(BaseRepository[CandidateProfile]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, CandidateProfile)

    async def get_by_candidate_id(self, candidate_id: UUID) -> CandidateProfile | None:
        result = await self.session.execute(
            select(CandidateProfile).where(CandidateProfile.candidate_id == candidate_id)
        )
        return result.scalar_one_or_none()


class SyncCandidateProfileRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_candidate_id(self, candidate_id: UUID) -> CandidateProfile | None:
        return self.session.execute(
            select(CandidateProfile).where(CandidateProfile.candidate_id == candidate_id)
        ).scalar_one_or_none()

    def upsert(
        self,
        *,
        candidate_id: UUID,
        source_resume_id: UUID | None,
        observed: dict,
        provided_by_user: dict,
        profile: dict,
        profile_version: str,
    ) -> CandidateProfile:
        existing = self.get_by_candidate_id(candidate_id)
        if existing is None:
            row = CandidateProfile(
                candidate_id=candidate_id,
                source_resume_id=source_resume_id,
                observed=observed,
                provided_by_user=provided_by_user,
                profile=profile,
                profile_version=profile_version,
            )
            self.session.add(row)
            self.session.flush()
            self.session.refresh(row)
            return row

        existing.source_resume_id = source_resume_id
        existing.observed = observed
        existing.provided_by_user = provided_by_user
        existing.profile = profile
        existing.profile_version = profile_version
        self.session.flush()
        self.session.refresh(existing)
        return existing
