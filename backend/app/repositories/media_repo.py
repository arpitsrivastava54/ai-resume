from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.media import Media
from app.repositories.base_repo import BaseRepository


class MediaRepository(BaseRepository[Media]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Media)

    async def get_owned_by_candidate(
        self,
        media_id: UUID,
        candidate_id: UUID,
    ) -> Media | None:
        result = await self.session.execute(
            select(Media).where(
                Media.id == media_id,
                Media.uploaded_by == candidate_id,
            )
        )
        return result.scalar_one_or_none()

    async def list_by_uploader(
        self,
        candidate_id: UUID,
        *,
        skip: int = 0,
        limit: int = 50,
    ) -> list[Media]:
        result = await self.session.execute(
            select(Media)
            .where(Media.uploaded_by == candidate_id)
            .order_by(Media.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())
