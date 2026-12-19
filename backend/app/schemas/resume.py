from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.enums import ResumeFileType, ResumeStatus
from app.schemas.media import MediaResponse
from app.schemas.normalized_resume import NormalizedResumeResponse
from app.schemas.structured_resume import StructuredResumeResponse


class ResumeCreateRequest(BaseModel):
    media_id: UUID
    set_as_active: bool = True


class ResumeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    candidate_id: UUID
    media_id: UUID
    file_type: ResumeFileType
    status: ResumeStatus
    is_active: bool
    error_message: str | None = None
    raw_text: str | None = None
    parser_version: str | None = None
    parse_metadata: dict[str, Any] | None = None
    structured_resume: StructuredResumeResponse | None = None
    normalized_resume: NormalizedResumeResponse | None = None
    media: MediaResponse
    created_at: datetime
    updated_at: datetime


class ResumeListResponse(BaseModel):
    items: list[ResumeResponse]
    total: int = Field(ge=0)
