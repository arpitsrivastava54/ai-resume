import logging
from uuid import UUID

from app.core.exceptions import AppError
from app.db.sync_session import get_sync_db
from app.services.recommendation.embedding_service import (
    upsert_candidate_embeddings,
    upsert_job_embeddings,
)
from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name="embedding.candidate", bind=True, max_retries=2)
def embed_candidate_task(self, candidate_id: str) -> dict:
    candidate_uuid = UUID(candidate_id)
    with get_sync_db() as session:
        try:
            row = upsert_candidate_embeddings(session, candidate_uuid)
        except AppError as exc:
            logger.exception("Candidate embedding failed for %s: %s", candidate_id, exc.message)
            return {"status": "failed", "reason": exc.message}
        except Exception as exc:
            logger.exception("Unexpected candidate embedding error for %s", candidate_id)
            if self.request.retries >= self.max_retries:
                return {"status": "failed", "reason": str(exc)}
            raise self.retry(exc=exc, countdown=15) from exc

        return {
            "status": "ready",
            "candidate_id": candidate_id,
            "content_hash": row.content_hash,
            "model_used": row.model_used,
        }


@celery_app.task(name="embedding.job", bind=True, max_retries=2)
def embed_job_task(self, job_id: str) -> dict:
    job_uuid = UUID(job_id)
    with get_sync_db() as session:
        try:
            row = upsert_job_embeddings(session, job_uuid)
        except AppError as exc:
            logger.exception("Job embedding failed for %s: %s", job_id, exc.message)
            return {"status": "failed", "reason": exc.message}
        except Exception as exc:
            logger.exception("Unexpected job embedding error for %s", job_id)
            if self.request.retries >= self.max_retries:
                return {"status": "failed", "reason": str(exc)}
            raise self.retry(exc=exc, countdown=15) from exc

        return {
            "status": "ready",
            "job_id": job_id,
            "content_hash": row.content_hash,
            "model_used": row.model_used,
        }
