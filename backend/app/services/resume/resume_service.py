from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.enums import ResumeFileType, ResumeStatus
from app.models.resume import Resume
from app.repositories.media_repo import MediaRepository
from app.repositories.resume_repo import ResumeRepository
from app.schemas.media import MediaResponse
from app.schemas.resume import ResumeCreateRequest, ResumeListResponse, ResumeResponse
class ResumeService:
    def __init__(self, session: AsyncSession) -> None:
        self.repo = ResumeRepository(session)
        self.media_repo = MediaRepository(session)

    async def create_from_media(
        self,
        *,
        candidate_id: UUID,
        payload: ResumeCreateRequest,
    ) -> ResumeResponse:
        media = await self.media_repo.get_owned_by_candidate(
            payload.media_id,
            candidate_id,
        )
        if media is None:
            raise NotFoundError("Media not found")

        existing = await self.repo.get_by_media_id(payload.media_id)
        if existing is not None:
            raise ConflictError("This media file is already linked to a resume")

        # Re-validate file type from stored metadata is not enough — we need bytes
        # for Step 4 parser we'll fetch from public_url; here validate from media record
        file_type = _resolve_resume_file_type(media.original_filename, media.content_type)

        if payload.set_as_active:
            await self.repo.clear_active_for_candidate(candidate_id)

        resume = Resume(
            candidate_id=candidate_id,
            media_id=media.id,
            file_type=file_type.value,
            status=ResumeStatus.UPLOADED.value,
            is_active=payload.set_as_active,
        )
        resume = await self.repo.create(resume)
        return _to_resume_response(resume, media)

    async def list_for_candidate(self, candidate_id: UUID) -> ResumeListResponse:
        rows = await self.repo.list_with_media(candidate_id)
        items = [_to_resume_response(resume, media) for resume, media in rows]
        return ResumeListResponse(items=items, total=len(items))

    async def get_owned(self, resume_id: UUID, candidate_id: UUID) -> ResumeResponse:
        row = await self.repo.get_with_media_for_candidate(resume_id, candidate_id)
        if row is None:
            raise NotFoundError("Resume not found")
        resume, media = row
        return _to_resume_response(resume, media)

    async def set_active(self, resume_id: UUID, candidate_id: UUID) -> ResumeResponse:
        row = await self.repo.get_with_media_for_candidate(resume_id, candidate_id)
        if row is None:
            raise NotFoundError("Resume not found")
        resume, media = row
        await self.repo.clear_active_for_candidate(candidate_id)
        resume = await self.repo.update(resume, {"is_active": True})
        return _to_resume_response(resume, media)


def _resolve_resume_file_type(filename: str, content_type: str) -> ResumeFileType:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext == ResumeFileType.PDF.value or "pdf" in content_type:
        return ResumeFileType.PDF
    if ext == ResumeFileType.DOCX.value or "wordprocessingml" in content_type:
        return ResumeFileType.DOCX
    raise ConflictError(
        "Media file is not a supported resume format (PDF or DOCX only)",
        details={"filename": filename, "content_type": content_type},
    )


def _to_resume_response(resume: Resume, media) -> ResumeResponse:
    return ResumeResponse(
        id=resume.id,
        candidate_id=resume.candidate_id,
        media_id=resume.media_id,
        file_type=ResumeFileType(resume.file_type),
        status=ResumeStatus(resume.status),
        is_active=resume.is_active,
        error_message=resume.error_message,
        media=MediaResponse.model_validate(media),
        created_at=resume.created_at,
        updated_at=resume.updated_at,
    )
