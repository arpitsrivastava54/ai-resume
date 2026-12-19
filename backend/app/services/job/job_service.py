from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.enums import JobStatus
from app.models.job import Job
from app.models.job_profile import JobProfile
from app.repositories.job_repo import JobProfileRepository, JobRepository
from app.schemas.job import JobCreateRequest, JobListResponse, JobResponse
from app.schemas.job_profile import JobProfileData, JobProfileResponse
from app.schemas.normalized_resume import SkillResolution


class JobService:
    def __init__(self, session: AsyncSession) -> None:
        self.repo = JobRepository(session)
        self.profile_repo = JobProfileRepository(session)

    async def create(
        self,
        *,
        created_by: UUID,
        payload: JobCreateRequest,
    ) -> JobResponse:
        job = Job(
            created_by=created_by,
            raw_description=payload.raw_description.strip(),
            title_hint=payload.title_hint,
            company_hint=payload.company_hint,
            source=payload.source.value,
            source_job_id=payload.source_job_id,
            job_url=str(payload.job_url) if payload.job_url else None,
            status=JobStatus.PENDING.value,
        )
        job = await self.repo.create(job)
        await self.repo.session.commit()
        _enqueue_process(job.id)
        return _to_job_response(job)

    async def list_mine(self, candidate_id: UUID) -> JobListResponse:
        jobs = await self.repo.list_by_creator(candidate_id)
        items = []
        for job in jobs:
            profile = await self.profile_repo.get_by_job_id(job.id)
            items.append(_to_job_response(job, profile))
        return JobListResponse(items=items, total=len(items))

    async def list_ready(self, *, skip: int = 0, limit: int = 50) -> JobListResponse:
        jobs = await self.repo.list_ready(skip=skip, limit=limit)
        items = []
        for job in jobs:
            profile = await self.profile_repo.get_by_job_id(job.id)
            items.append(_to_job_response(job, profile))
        return JobListResponse(items=items, total=len(items))

    async def get(self, job_id: UUID) -> JobResponse:
        job = await self.repo.get_by_id(job_id)
        if job is None:
            raise NotFoundError("Job not found")
        profile = await self.profile_repo.get_by_job_id(job.id)
        return _to_job_response(job, profile)

    async def get_profile(self, job_id: UUID) -> JobProfileResponse:
        job = await self.repo.get_by_id(job_id)
        if job is None:
            raise NotFoundError("Job not found")
        profile = await self.profile_repo.get_by_job_id(job_id)
        if profile is None:
            raise NotFoundError("Job profile not available yet")
        return _to_profile_response(profile)

    async def reprocess(self, job_id: UUID, candidate_id: UUID) -> JobResponse:
        job = await self.repo.get_by_id(job_id)
        if job is None:
            raise NotFoundError("Job not found")
        if job.created_by != candidate_id:
            raise NotFoundError("Job not found")

        job = await self.repo.update(
            job,
            {
                "status": JobStatus.PENDING.value,
                "error_message": None,
            },
        )
        await self.repo.session.commit()
        _enqueue_process(job.id)
        profile = await self.profile_repo.get_by_job_id(job.id)
        return _to_job_response(job, profile)


def _enqueue_process(job_id: UUID) -> None:
    from app.workers.tasks.job_tasks import process_job_task

    process_job_task.delay(str(job_id))


def _to_profile_response(row: JobProfile) -> JobProfileResponse:
    return JobProfileResponse(
        id=row.id,
        job_id=row.job_id,
        data=JobProfileData.model_validate(row.data),
        skill_resolutions=[
            SkillResolution.model_validate(item) for item in (row.skill_resolutions or [])
        ],
        unresolved_skills=list(row.unresolved_skills or []),
        model_used=row.model_used,
        prompt_version=row.prompt_version,
        schema_version=row.schema_version,
        normalization_version=row.normalization_version,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


def _to_job_response(job: Job, profile: JobProfile | None = None) -> JobResponse:
    from app.enums import JobSource, JobStatus

    return JobResponse(
        id=job.id,
        created_by=job.created_by,
        raw_description=job.raw_description,
        title_hint=job.title_hint,
        company_hint=job.company_hint,
        source=JobSource(job.source),
        source_job_id=job.source_job_id,
        job_url=job.job_url,
        status=JobStatus(job.status),
        error_message=job.error_message,
        profile=_to_profile_response(profile) if profile else None,
        created_at=job.created_at,
        updated_at=job.updated_at,
    )
