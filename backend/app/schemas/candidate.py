from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.enums import ExperienceLevel, WorkMode


class CandidateRegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    full_name: str = Field(min_length=1, max_length=255)


class CandidateLoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class CandidatePreferencesUpdate(BaseModel):
    target_role: str | None = Field(default=None, max_length=255)
    experience_level: ExperienceLevel | None = None
    preferred_location: str | None = Field(default=None, max_length=255)
    work_mode: WorkMode | None = None
    bio: str | None = None
    full_name: str | None = Field(default=None, min_length=1, max_length=255)


class CandidateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: EmailStr
    full_name: str
    is_active: bool
    target_role: str | None = None
    experience_level: str | None = None
    preferred_location: str | None = None
    work_mode: str | None = None
    bio: str | None = None
    created_at: datetime
    updated_at: datetime


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    candidate: CandidateResponse
