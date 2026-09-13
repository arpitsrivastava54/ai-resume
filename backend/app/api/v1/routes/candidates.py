from fastapi import APIRouter

from app.core.dependencies import CurrentCandidate, DbSession
from app.schemas.candidate import CandidatePreferencesUpdate, CandidateResponse
from app.services.candidate.candidate_service import CandidateService

router = APIRouter()


@router.get("/me", response_model=CandidateResponse)
async def get_me(current: CurrentCandidate) -> CandidateResponse:
    return CandidateResponse.model_validate(current)


@router.patch("/me", response_model=CandidateResponse)
async def update_me(
    payload: CandidatePreferencesUpdate,
    current: CurrentCandidate,
    db: DbSession,
) -> CandidateResponse:
    service = CandidateService(db)
    return await service.update_me(current.id, payload)
