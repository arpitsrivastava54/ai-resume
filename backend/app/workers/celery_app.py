from celery import Celery

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "resume_ai",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=[
        "app.workers.tasks.resume_tasks",
        "app.workers.tasks.job_tasks",
        "app.workers.tasks.embedding_tasks",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    # Prefer reliability over speed for resume processing
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)
