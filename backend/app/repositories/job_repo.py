from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session

from app.models.job import Job
from app.models.job_profile import JobProfile
from app.repositories.base_repo import BaseRepository


class JobRepository(BaseRepository[Job]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Job)

    async def list_recent(self, *, skip: int = 0, limit: int = 50) -> list[Job]:
        result = await self.session.execute(
            select(Job).order_by(Job.created_at.desc()).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def list_ready(self, *, skip: int = 0, limit: int = 50) -> list[Job]:
        from app.enums import JobStatus

        result = await self.session.execute(
            select(Job)
            .where(Job.status == JobStatus.READY.value)
            .order_by(Job.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def list_by_creator(
        self,
        candidate_id: UUID,
        *,
        skip: int = 0,
        limit: int = 50,
    ) -> list[Job]:
        result = await self.session.execute(
            select(Job)
            .where(Job.created_by == candidate_id)
            .order_by(Job.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())


class JobProfileRepository(BaseRepository[JobProfile]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, JobProfile)

    async def get_by_job_id(self, job_id: UUID) -> JobProfile | None:
        result = await self.session.execute(
            select(JobProfile).where(JobProfile.job_id == job_id)
        )
        return result.scalar_one_or_none()


class SyncJobProfileRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_job_id(self, job_id: UUID) -> JobProfile | None:
        return self.session.execute(
            select(JobProfile).where(JobProfile.job_id == job_id)
        ).scalar_one_or_none()

    def upsert(
        self,
        *,
        job_id: UUID,
        data: dict,
        skill_resolutions: list[dict],
        unresolved_skills: list[str],
        model_used: str,
        prompt_version: str,
        schema_version: str,
        normalization_version: str,
    ) -> JobProfile:
        existing = self.get_by_job_id(job_id)
        if existing is None:
            row = JobProfile(
                job_id=job_id,
                data=data,
                skill_resolutions=skill_resolutions,
                unresolved_skills=unresolved_skills,
                model_used=model_used,
                prompt_version=prompt_version,
                schema_version=schema_version,
                normalization_version=normalization_version,
            )
            self.session.add(row)
            self.session.flush()
            self.session.refresh(row)
            return row

        existing.data = data
        existing.skill_resolutions = skill_resolutions
        existing.unresolved_skills = unresolved_skills
        existing.model_used = model_used
        existing.prompt_version = prompt_version
        existing.schema_version = schema_version
        existing.normalization_version = normalization_version
        self.session.flush()
        self.session.refresh(existing)
        return existing
