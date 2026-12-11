from uuid import UUID

from fastapi import APIRouter, File, UploadFile, status

from app.core.dependencies import CurrentCandidate, DbSession
from app.schemas.media import MediaListResponse, MediaResponse
from app.services.media.media_service import MediaService

router = APIRouter()


@router.post(
    "",
    response_model=MediaResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_media(
    current: CurrentCandidate,
    db: DbSession,
    file: UploadFile = File(...),
) -> MediaResponse:
    content = await file.read()
    service = MediaService(db)
    return await service.upload(
        uploaded_by=current.id,
        filename=file.filename or "file",
        content_type=file.content_type,
        content=content,
    )


@router.get("", response_model=MediaListResponse)
async def list_media(
    current: CurrentCandidate,
    db: DbSession,
) -> MediaListResponse:
    service = MediaService(db)
    return await service.list_for_candidate(current.id)


@router.get("/{media_id}", response_model=MediaResponse)
async def get_media(
    media_id: UUID,
    current: CurrentCandidate,
    db: DbSession,
) -> MediaResponse:
    service = MediaService(db)
    return await service.get_owned(media_id, current.id)
