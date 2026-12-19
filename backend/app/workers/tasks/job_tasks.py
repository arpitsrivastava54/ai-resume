import logging
from uuid import UUID

from app.core.exceptions import AppError
from app.db.sync_session import get_sync_db
from app.enums import JobStatus
from app.models.job import Job
from app.repositories.job_repo import SyncJobProfileRepository
from app.services.job.job_normalization_service import normalize_job_profile
from app.services.job.job_parser_service import (
    PROMPT_VERSION,
    SCHEMA_VERSION,
    parse_job_description,
)
from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name="job.process", bind=True, max_retries=2)
def process_job_task(self, job_id: str) -> dict:
    """Parse JD with LLM, normalize skills, persist JobProfile."""
    job_uuid = UUID(job_id)

    with get_sync_db() as session:
        job = session.get(Job, job_uuid)
        if job is None:
            return {"status": "skipped", "reason": "not_found"}

        job.status = JobStatus.PROCESSING.value
        job.error_message = None
        session.flush()

        try:
            parsed, model_used = parse_job_description(
                job.raw_description,
                title_hint=job.title_hint,
                company_hint=job.company_hint,
            )
            # Carry ingestion metadata into profile
            parsed.metadata.source = parsed.metadata.source or job.source
            parsed.metadata.source_job_id = parsed.metadata.source_job_id or job.source_job_id
            parsed.metadata.job_url = parsed.metadata.job_url or job.job_url
            if job.title_hint and not parsed.job_information.title:
                parsed.job_information.title = job.title_hint
            if job.company_hint and not parsed.job_information.company:
                parsed.job_information.company = job.company_hint

            normalized = normalize_job_profile(session, parsed)
        except AppError as exc:
            job.status = JobStatus.FAILED.value
            job.error_message = exc.message
            logger.exception("Job processing failed for %s: %s", job_id, exc.message)
            return {"status": "failed", "reason": exc.message}
        except Exception as exc:
            logger.exception("Unexpected job processing error for %s", job_id)
            if self.request.retries >= self.max_retries:
                job.status = JobStatus.FAILED.value
                job.error_message = f"Unexpected job processing failure: {exc}"
                return {"status": "failed", "reason": str(exc)}
            session.rollback()
            raise self.retry(exc=exc, countdown=15) from exc

        SyncJobProfileRepository(session).upsert(
            job_id=job_uuid,
            data=normalized.data.model_dump(mode="json"),
            skill_resolutions=[r.model_dump(mode="json") for r in normalized.skill_resolutions],
            unresolved_skills=normalized.unresolved_skills,
            model_used=model_used,
            prompt_version=PROMPT_VERSION,
            schema_version=SCHEMA_VERSION,
            normalization_version=normalized.normalization_version,
        )

        job.status = JobStatus.READY.value
        job.error_message = None

    from app.workers.tasks.embedding_tasks import embed_job_task

    embed_job_task.delay(job_id)
    return {
        "status": "ready",
        "job_id": job_id,
        "title": normalized.data.job_information.title,
        "required_skills": normalized.data.professional_requirements.required_skills,
        "unresolved_skills": normalized.unresolved_skills,
    }
