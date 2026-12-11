from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.media import Media
from app.models.resume import Resume
from app.repositories.base_repo import BaseRepository


class ResumeRepository(BaseRepository[Resume]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Resume)

    async def get_by_media_id(self, media_id: UUID) -> Resume | None:
        result = await self.session.execute(
            select(Resume).where(Resume.media_id == media_id)
        )
        return result.scalar_one_or_none()

    async def list_with_media(
        self,
        candidate_id: UUID,
        *,
        skip: int = 0,
        limit: int = 50,
    ) -> list[tuple[Resume, Media]]:
        result = await self.session.execute(
            select(Resume, Media)
            .join(Media, Resume.media_id == Media.id)
            .where(Resume.candidate_id == candidate_id)
            .order_by(Resume.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.all())

    async def get_with_media_for_candidate(
        self,
        resume_id: UUID,
        candidate_id: UUID,
    ) -> tuple[Resume, Media] | None:
        result = await self.session.execute(
            select(Resume, Media)
            .join(Media, Resume.media_id == Media.id)
            .where(
                Resume.id == resume_id,
                Resume.candidate_id == candidate_id,
            )
        )
        row = result.one_or_none()
        return row

    async def clear_active_for_candidate(self, candidate_id: UUID) -> None:
        await self.session.execute(
            update(Resume)
            .where(Resume.candidate_id == candidate_id, Resume.is_active.is_(True))
            .values(is_active=False)
        )
