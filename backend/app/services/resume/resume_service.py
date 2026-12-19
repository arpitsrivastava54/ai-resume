from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.enums import ResumeFileType, ResumeStatus
from app.models.normalized_resume import NormalizedResume
from app.models.resume import Resume
from app.models.structured_resume import StructuredResume
from app.repositories.media_repo import MediaRepository
from app.repositories.normalized_resume_repo import NormalizedResumeRepository
from app.repositories.resume_repo import ResumeRepository
from app.repositories.structured_resume_repo import StructuredResumeRepository
from app.schemas.media import MediaResponse
from app.schemas.normalized_resume import (
    NormalizedResumeData,
    NormalizedResumeResponse,
    SkillResolution,
)
from app.schemas.resume import ResumeCreateRequest, ResumeListResponse, ResumeResponse
from app.schemas.structured_resume import StructuredResumeData, StructuredResumeResponse


class ResumeService:
    def __init__(self, session: AsyncSession) -> None:
        self.repo = ResumeRepository(session)
        self.media_repo = MediaRepository(session)
        self.structured_repo = StructuredResumeRepository(session)
        self.normalized_repo = NormalizedResumeRepository(session)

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
        await self.repo.session.commit()
        _enqueue_parse(resume.id)

        return _to_resume_response(resume, media)

    async def list_for_candidate(self, candidate_id: UUID) -> ResumeListResponse:
        rows = await self.repo.list_with_media(candidate_id)
        items = []
        for resume, media in rows:
            structured = await self.structured_repo.get_by_resume_id(resume.id)
            normalized = await self.normalized_repo.get_by_resume_id(resume.id)
            items.append(_to_resume_response(resume, media, structured, normalized))
        return ResumeListResponse(items=items, total=len(items))

    async def get_owned(self, resume_id: UUID, candidate_id: UUID) -> ResumeResponse:
        row = await self.repo.get_with_media_for_candidate(resume_id, candidate_id)
        if row is None:
            raise NotFoundError("Resume not found")
        resume, media = row
        structured = await self.structured_repo.get_by_resume_id(resume.id)
        normalized = await self.normalized_repo.get_by_resume_id(resume.id)
        return _to_resume_response(resume, media, structured, normalized)

    async def get_structured(
        self,
        resume_id: UUID,
        candidate_id: UUID,
    ) -> StructuredResumeResponse:
        row = await self.repo.get_with_media_for_candidate(resume_id, candidate_id)
        if row is None:
            raise NotFoundError("Resume not found")
        structured = await self.structured_repo.get_by_resume_id(resume_id)
        if structured is None:
            raise NotFoundError("Structured resume not available yet")
        return _to_structured_response(structured)

    async def get_normalized(
        self,
        resume_id: UUID,
        candidate_id: UUID,
    ) -> NormalizedResumeResponse:
        row = await self.repo.get_with_media_for_candidate(resume_id, candidate_id)
        if row is None:
            raise NotFoundError("Resume not found")
        normalized = await self.normalized_repo.get_by_resume_id(resume_id)
        if normalized is None:
            raise NotFoundError("Normalized resume not available yet")
        return _to_normalized_response(normalized)

    async def set_active(self, resume_id: UUID, candidate_id: UUID) -> ResumeResponse:
        row = await self.repo.get_with_media_for_candidate(resume_id, candidate_id)
        if row is None:
            raise NotFoundError("Resume not found")
        resume, media = row
        await self.repo.clear_active_for_candidate(candidate_id)
        resume = await self.repo.update(resume, {"is_active": True})
        await self.repo.session.commit()
        _enqueue_profile_rebuild(candidate_id)

        structured = await self.structured_repo.get_by_resume_id(resume.id)
        normalized = await self.normalized_repo.get_by_resume_id(resume.id)
        return _to_resume_response(resume, media, structured, normalized)

    async def reprocess(self, resume_id: UUID, candidate_id: UUID) -> ResumeResponse:
        """Clear parse + extraction + normalization and re-queue the full pipeline."""
        row = await self.repo.get_with_media_for_candidate(resume_id, candidate_id)
        if row is None:
            raise NotFoundError("Resume not found")
        resume, media = row

        await self.normalized_repo.delete_by_resume_id(resume.id)
        await self.structured_repo.delete_by_resume_id(resume.id)
        resume = await self.repo.update(
            resume,
            {
                "status": ResumeStatus.UPLOADED.value,
                "error_message": None,
                "raw_text": None,
                "parser_version": None,
                "parse_metadata": None,
            },
        )
        await self.repo.session.commit()
        _enqueue_parse(resume.id)
        return _to_resume_response(resume, media)


def _enqueue_parse(resume_id: UUID) -> None:
    from app.workers.tasks.resume_tasks import parse_resume_task

    parse_resume_task.delay(str(resume_id))


def _enqueue_profile_rebuild(candidate_id: UUID) -> None:
    from app.workers.tasks.resume_tasks import build_candidate_profile_task

    build_candidate_profile_task.delay(str(candidate_id))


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


def _to_structured_response(row: StructuredResume) -> StructuredResumeResponse:
    return StructuredResumeResponse(
        id=row.id,
        resume_id=row.resume_id,
        data=StructuredResumeData.model_validate(row.data),
        model_used=row.model_used,
        prompt_version=row.prompt_version,
        schema_version=row.schema_version,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


def _to_normalized_response(row: NormalizedResume) -> NormalizedResumeResponse:
    return NormalizedResumeResponse(
        id=row.id,
        resume_id=row.resume_id,
        data=NormalizedResumeData.model_validate(row.data),
        skill_resolutions=[SkillResolution.model_validate(item) for item in row.skill_resolutions],
        unresolved_skills=list(row.unresolved_skills or []),
        normalization_version=row.normalization_version,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


def _to_resume_response(
    resume: Resume,
    media,
    structured: StructuredResume | None = None,
    normalized: NormalizedResume | None = None,
) -> ResumeResponse:
    return ResumeResponse(
        id=resume.id,
        candidate_id=resume.candidate_id,
        media_id=resume.media_id,
        file_type=ResumeFileType(resume.file_type),
        status=ResumeStatus(resume.status),
        is_active=resume.is_active,
        error_message=resume.error_message,
        raw_text=resume.raw_text,
        parser_version=resume.parser_version,
        parse_metadata=resume.parse_metadata,
        structured_resume=_to_structured_response(structured) if structured else None,
        normalized_resume=_to_normalized_response(normalized) if normalized else None,
        media=MediaResponse.model_validate(media),
        created_at=resume.created_at,
        updated_at=resume.updated_at,
    )
