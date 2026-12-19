from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session

from app.models.structured_resume import StructuredResume
from app.repositories.base_repo import BaseRepository


class StructuredResumeRepository(BaseRepository[StructuredResume]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, StructuredResume)

    async def get_by_resume_id(self, resume_id: UUID) -> StructuredResume | None:
        result = await self.session.execute(
            select(StructuredResume).where(StructuredResume.resume_id == resume_id)
        )
        return result.scalar_one_or_none()

    async def delete_by_resume_id(self, resume_id: UUID) -> None:
        existing = await self.get_by_resume_id(resume_id)
        if existing is not None:
            await self.delete(existing)


class SyncStructuredResumeRepository:
    """Sync helpers for Celery workers."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_resume_id(self, resume_id: UUID) -> StructuredResume | None:
        return self.session.execute(
            select(StructuredResume).where(StructuredResume.resume_id == resume_id)
        ).scalar_one_or_none()

    def upsert(
        self,
        *,
        resume_id: UUID,
        data: dict,
        model_used: str,
        prompt_version: str,
        schema_version: str,
    ) -> StructuredResume:
        existing = self.get_by_resume_id(resume_id)
        if existing is None:
            row = StructuredResume(
                resume_id=resume_id,
                data=data,
                model_used=model_used,
                prompt_version=prompt_version,
                schema_version=schema_version,
            )
            self.session.add(row)
            self.session.flush()
            self.session.refresh(row)
            return row

        existing.data = data
        existing.model_used = model_used
        existing.prompt_version = prompt_version
        existing.schema_version = schema_version
        self.session.flush()
        self.session.refresh(existing)
        return existing

    def delete_by_resume_id(self, resume_id: UUID) -> None:
        existing = self.get_by_resume_id(resume_id)
        if existing is not None:
            self.session.delete(existing)
            self.session.flush()
