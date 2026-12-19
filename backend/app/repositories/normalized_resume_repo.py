from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session

from app.models.normalized_resume import NormalizedResume
from app.repositories.base_repo import BaseRepository


class NormalizedResumeRepository(BaseRepository[NormalizedResume]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, NormalizedResume)

    async def get_by_resume_id(self, resume_id: UUID) -> NormalizedResume | None:
        result = await self.session.execute(
            select(NormalizedResume).where(NormalizedResume.resume_id == resume_id)
        )
        return result.scalar_one_or_none()

    async def delete_by_resume_id(self, resume_id: UUID) -> None:
        existing = await self.get_by_resume_id(resume_id)
        if existing is not None:
            await self.delete(existing)


class SyncNormalizedResumeRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_resume_id(self, resume_id: UUID) -> NormalizedResume | None:
        return self.session.execute(
            select(NormalizedResume).where(NormalizedResume.resume_id == resume_id)
        ).scalar_one_or_none()

    def upsert(
        self,
        *,
        resume_id: UUID,
        data: dict,
        skill_resolutions: list[dict],
        unresolved_skills: list[str],
        normalization_version: str,
    ) -> NormalizedResume:
        existing = self.get_by_resume_id(resume_id)
        if existing is None:
            row = NormalizedResume(
                resume_id=resume_id,
                data=data,
                skill_resolutions=skill_resolutions,
                unresolved_skills=unresolved_skills,
                normalization_version=normalization_version,
            )
            self.session.add(row)
            self.session.flush()
            self.session.refresh(row)
            return row

        existing.data = data
        existing.skill_resolutions = skill_resolutions
        existing.unresolved_skills = unresolved_skills
        existing.normalization_version = normalization_version
        self.session.flush()
        self.session.refresh(existing)
        return existing

    def delete_by_resume_id(self, resume_id: UUID) -> None:
        existing = self.get_by_resume_id(resume_id)
        if existing is not None:
            self.session.delete(existing)
            self.session.flush()
