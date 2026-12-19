import logging
from uuid import UUID

from sqlalchemy import select

from app.core.exceptions import AppError
from app.db.sync_session import get_sync_db
from app.enums import ResumeFileType, ResumeStatus
from app.models.media import Media
from app.models.resume import Resume
from app.repositories.normalized_resume_repo import SyncNormalizedResumeRepository
from app.repositories.structured_resume_repo import SyncStructuredResumeRepository
from app.schemas.structured_resume import StructuredResumeData
from app.services.resume.extraction_service import (
    PROMPT_VERSION,
    SCHEMA_VERSION,
    extract_structured_resume,
)
from app.services.resume.normalization_service import normalize_structured_resume
from app.services.resume.parser_service import parse_resume_bytes
from app.utils.download import download_bytes
from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name="resume.parse", bind=True, max_retries=2)
def parse_resume_task(self, resume_id: str) -> dict:
    """Download + parse resume text, then hand off to LLM extraction."""
    resume_uuid = UUID(resume_id)

    with get_sync_db() as session:
        resume = session.get(Resume, resume_uuid)
        if resume is None:
            logger.warning("Resume not found for parse task: %s", resume_id)
            return {"status": "skipped", "reason": "not_found"}

        media = session.execute(
            select(Media).where(Media.id == resume.media_id)
        ).scalar_one_or_none()
        if media is None:
            resume.status = ResumeStatus.FAILED.value
            resume.error_message = "Linked media record is missing"
            return {"status": "failed", "reason": "media_missing"}

        resume.status = ResumeStatus.PROCESSING.value
        resume.error_message = None
        session.flush()

        try:
            file_bytes = download_bytes(media.public_url)
            parsed = parse_resume_bytes(
                file_bytes=file_bytes,
                file_type=ResumeFileType(resume.file_type),
            )
        except AppError as exc:
            resume.status = ResumeStatus.FAILED.value
            resume.error_message = exc.message
            logger.exception("Resume parse failed for %s: %s", resume_id, exc.message)
            return {"status": "failed", "reason": exc.message}
        except Exception as exc:
            logger.exception("Unexpected resume parse error for %s", resume_id)
            if self.request.retries >= self.max_retries:
                resume.status = ResumeStatus.FAILED.value
                resume.error_message = f"Unexpected parse failure: {exc}"
                return {"status": "failed", "reason": str(exc)}
            session.rollback()
            raise self.retry(exc=exc, countdown=10) from exc

        resume.raw_text = parsed.raw_text
        resume.parser_version = parsed.parser_version
        resume.parse_metadata = {
            "page_count": parsed.page_count,
            "section_hints": parsed.section_hints,
            "char_count": len(parsed.raw_text),
        }
        session.flush()

    extract_resume_task.delay(resume_id)
    return {
        "status": "parsed",
        "resume_id": resume_id,
        "char_count": len(parsed.raw_text),
        "section_hints": parsed.section_hints,
    }


@celery_app.task(name="resume.extract", bind=True, max_retries=2)
def extract_resume_task(self, resume_id: str) -> dict:
    """LLM #1 structured extraction, then enqueue normalization."""
    resume_uuid = UUID(resume_id)

    with get_sync_db() as session:
        resume = session.get(Resume, resume_uuid)
        if resume is None:
            return {"status": "skipped", "reason": "not_found"}

        if not resume.raw_text:
            resume.status = ResumeStatus.FAILED.value
            resume.error_message = "Cannot extract: resume has no raw text"
            return {"status": "failed", "reason": "missing_raw_text"}

        resume.status = ResumeStatus.PROCESSING.value
        resume.error_message = None
        session.flush()

        try:
            data, model_used = extract_structured_resume(resume.raw_text)
        except AppError as exc:
            resume.status = ResumeStatus.FAILED.value
            resume.error_message = exc.message
            logger.exception("Resume extraction failed for %s: %s", resume_id, exc.message)
            return {"status": "failed", "reason": exc.message}
        except Exception as exc:
            logger.exception("Unexpected resume extraction error for %s", resume_id)
            if self.request.retries >= self.max_retries:
                resume.status = ResumeStatus.FAILED.value
                resume.error_message = f"Unexpected extraction failure: {exc}"
                return {"status": "failed", "reason": str(exc)}
            session.rollback()
            raise self.retry(exc=exc, countdown=15) from exc

        SyncStructuredResumeRepository(session).upsert(
            resume_id=resume_uuid,
            data=data.model_dump(mode="json"),
            model_used=model_used,
            prompt_version=PROMPT_VERSION,
            schema_version=SCHEMA_VERSION,
        )
        session.flush()

    normalize_resume_task.delay(resume_id)
    return {
        "status": "extracted",
        "resume_id": resume_id,
        "model_used": model_used,
        "skill_count": len(data.skills),
    }


@celery_app.task(name="resume.normalize", bind=True, max_retries=2)
def normalize_resume_task(self, resume_id: str) -> dict:
    """Canonicalize skills from structured extraction."""
    resume_uuid = UUID(resume_id)

    with get_sync_db() as session:
        resume = session.get(Resume, resume_uuid)
        if resume is None:
            return {"status": "skipped", "reason": "not_found"}

        structured_row = SyncStructuredResumeRepository(session).get_by_resume_id(resume_uuid)
        if structured_row is None:
            resume.status = ResumeStatus.FAILED.value
            resume.error_message = "Cannot normalize: structured resume missing"
            return {"status": "failed", "reason": "missing_structured"}

        resume.status = ResumeStatus.PROCESSING.value
        resume.error_message = None
        session.flush()

        try:
            structured = StructuredResumeData.model_validate(structured_row.data)
            result = normalize_structured_resume(session, structured)
        except AppError as exc:
            resume.status = ResumeStatus.FAILED.value
            resume.error_message = exc.message
            logger.exception("Resume normalization failed for %s: %s", resume_id, exc.message)
            return {"status": "failed", "reason": exc.message}
        except Exception as exc:
            logger.exception("Unexpected resume normalization error for %s", resume_id)
            if self.request.retries >= self.max_retries:
                resume.status = ResumeStatus.FAILED.value
                resume.error_message = f"Unexpected normalization failure: {exc}"
                return {"status": "failed", "reason": str(exc)}
            session.rollback()
            raise self.retry(exc=exc, countdown=10) from exc

        SyncNormalizedResumeRepository(session).upsert(
            resume_id=resume_uuid,
            data=result.data.model_dump(mode="json"),
            skill_resolutions=[r.model_dump(mode="json") for r in result.skill_resolutions],
            unresolved_skills=result.unresolved_skills,
            normalization_version=result.normalization_version,
        )

        resume.status = ResumeStatus.READY.value
        resume.error_message = None
        candidate_id = resume.candidate_id
        session.flush()

    # Build/refresh Candidate Profile from active ready resume + preferences
    build_candidate_profile_task.delay(str(candidate_id))

    return {
        "status": "ready",
        "resume_id": resume_id,
        "canonical_skills": result.data.skills,
        "unresolved_skills": result.unresolved_skills,
    }


@celery_app.task(name="candidate.build_profile", bind=True, max_retries=2)
def build_candidate_profile_task(self, candidate_id: str) -> dict:
    """Merge normalized resume (observed) with candidate preferences."""
    from app.services.candidate.profile_service import rebuild_profile_sync

    candidate_uuid = UUID(candidate_id)
    with get_sync_db() as session:
        try:
            profile = rebuild_profile_sync(session, candidate_uuid)
        except AppError as exc:
            logger.exception("Profile build failed for %s: %s", candidate_id, exc.message)
            return {"status": "failed", "reason": exc.message}
        except Exception as exc:
            logger.exception("Unexpected profile build error for %s", candidate_id)
            if self.request.retries >= self.max_retries:
                return {"status": "failed", "reason": str(exc)}
            raise self.retry(exc=exc, countdown=10) from exc

    score_candidate_resume_task.delay(candidate_id)
    from app.workers.tasks.embedding_tasks import embed_candidate_task

    embed_candidate_task.delay(candidate_id)
    return {
        "status": "ready",
        "candidate_id": candidate_id,
        "source_resume_id": str(profile.source_resume_id) if profile.source_resume_id else None,
        "skill_count": len(profile.observed.skills),
    }


@celery_app.task(name="candidate.score_resume", bind=True, max_retries=2)
def score_candidate_resume_task(self, candidate_id: str) -> dict:
    """Feature extraction + deterministic scoring (+ optional LLM explanation)."""
    from app.services.resume.score_pipeline import run_score_pipeline_sync

    candidate_uuid = UUID(candidate_id)
    with get_sync_db() as session:
        try:
            score = run_score_pipeline_sync(session, candidate_uuid)
        except AppError as exc:
            logger.exception("Resume scoring failed for %s: %s", candidate_id, exc.message)
            return {"status": "failed", "reason": exc.message}
        except Exception as exc:
            logger.exception("Unexpected resume scoring error for %s", candidate_id)
            if self.request.retries >= self.max_retries:
                return {"status": "failed", "reason": str(exc)}
            raise self.retry(exc=exc, countdown=15) from exc

        return {
            "status": "ready",
            "candidate_id": candidate_id,
            "overall_score": score.overall_score,
        }
