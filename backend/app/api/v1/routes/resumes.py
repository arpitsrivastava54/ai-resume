from uuid import UUID

from fastapi import APIRouter, status

from app.core.dependencies import CurrentCandidate, DbSession
from app.schemas.resume import ResumeCreateRequest, ResumeListResponse, ResumeResponse
from app.services.resume.resume_service import ResumeService

router = APIRouter()


@router.post(
    "",
    response_model=ResumeResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_resume(
    payload: ResumeCreateRequest,
    current: CurrentCandidate,
    db: DbSession,
) -> ResumeResponse:
    service = ResumeService(db)
    return await service.create_from_media(
        candidate_id=current.id,
        payload=payload,
    )


@router.get("", response_model=ResumeListResponse)
async def list_resumes(
    current: CurrentCandidate,
    db: DbSession,
) -> ResumeListResponse:
    service = ResumeService(db)
    return await service.list_for_candidate(current.id)


@router.get("/{resume_id}", response_model=ResumeResponse)
async def get_resume(
    resume_id: UUID,
    current: CurrentCandidate,
    db: DbSession,
) -> ResumeResponse:
    service = ResumeService(db)
    return await service.get_owned(resume_id, current.id)


@router.post("/{resume_id}/activate", response_model=ResumeResponse)
async def activate_resume(
    resume_id: UUID,
    current: CurrentCandidate,
    db: DbSession,
) -> ResumeResponse:
    service = ResumeService(db)
    return await service.set_active(resume_id, current.id)
