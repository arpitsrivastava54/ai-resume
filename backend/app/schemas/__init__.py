from app.schemas.candidate import (
    AuthResponse,
    CandidateLoginRequest,
    CandidatePreferencesUpdate,
    CandidateRegisterRequest,
    CandidateResponse,
    TokenResponse,
)
from app.schemas.candidate_profile import CandidateProfileResponse
from app.schemas.media import MediaListResponse, MediaResponse
from app.schemas.normalized_resume import NormalizedResumeResponse
from app.schemas.resume import ResumeCreateRequest, ResumeListResponse, ResumeResponse
from app.schemas.structured_resume import StructuredResumeData, StructuredResumeResponse

__all__ = [
    "AuthResponse",
    "CandidateLoginRequest",
    "CandidatePreferencesUpdate",
    "CandidateRegisterRequest",
    "CandidateResponse",
    "TokenResponse",
    "CandidateProfileResponse",
    "MediaListResponse",
    "MediaResponse",
    "NormalizedResumeResponse",
    "ResumeCreateRequest",
    "ResumeListResponse",
    "ResumeResponse",
    "StructuredResumeData",
    "StructuredResumeResponse",
]
