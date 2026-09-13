from fastapi import APIRouter, status

from app.core.dependencies import DbSession
from app.schemas.candidate import (
    AuthResponse,
    CandidateLoginRequest,
    CandidateRegisterRequest,
)
from app.services.candidate.candidate_service import CandidateService

router = APIRouter()


@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    payload: CandidateRegisterRequest,
    db: DbSession,
) -> AuthResponse:
    service = CandidateService(db)
    return await service.register(payload)


@router.post("/login", response_model=AuthResponse)
async def login(
    payload: CandidateLoginRequest,
    db: DbSession,
) -> AuthResponse:
    service = CandidateService(db)
    return await service.login(payload.email, payload.password)
