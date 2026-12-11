from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError, ProcessingError
from app.models.media import Media
from app.repositories.media_repo import MediaRepository
from app.schemas.media import MediaListResponse, MediaResponse
from app.services.media.providers.factory import get_storage_provider
from app.utils.file_utils import validate_file_upload


class MediaService:
    def __init__(self, session: AsyncSession) -> None:
        self.repo = MediaRepository(session)

    async def upload(
        self,
        *,
        uploaded_by: UUID,
        filename: str,
        content_type: str | None,
        content: bytes,
    ) -> MediaResponse:
        validated = validate_file_upload(
            filename=filename,
            content_type=content_type,
            content=content,
        )

        provider = get_storage_provider()
        object_key = f"{uploaded_by}/{uuid4()}"

        try:
            uploaded = provider.upload(
                file_bytes=validated.content,
                filename=validated.filename,
                content_type=validated.content_type,
                object_key=object_key,
            )
        except Exception as exc:
            raise ProcessingError(
                "Failed to upload file to storage provider",
                details={"provider": provider.provider_name, "reason": str(exc)},
            ) from exc

        media = Media(
            uploaded_by=uploaded_by,
            provider=provider.provider_name,
            original_filename=validated.filename,
            content_type=validated.content_type,
            file_size_bytes=uploaded.file_size_bytes,
            public_url=uploaded.public_url,
            provider_key=uploaded.provider_key,
            provider_metadata=uploaded.provider_metadata,
        )

        try:
            media = await self.repo.create(media)
        except Exception:
            try:
                provider.delete(uploaded.provider_key)
            except Exception:
                pass
            raise

        return MediaResponse.model_validate(media)

    async def get_owned(self, media_id: UUID, candidate_id: UUID) -> MediaResponse:
        media = await self._get_owned_entity(media_id, candidate_id)
        return MediaResponse.model_validate(media)

    async def list_for_candidate(self, candidate_id: UUID) -> MediaListResponse:
        items = await self.repo.list_by_uploader(candidate_id)
        responses = [MediaResponse.model_validate(item) for item in items]
        return MediaListResponse(items=responses, total=len(responses))

    async def _get_owned_entity(self, media_id: UUID, candidate_id: UUID) -> Media:
        media = await self.repo.get_owned_by_candidate(media_id, candidate_id)
        if media is None:
            raise NotFoundError("Media not found")
        return media
