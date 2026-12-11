from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.enums import ResumeFileType, ResumeStatus
from app.schemas.media import MediaResponse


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
    media: MediaResponse
    created_at: datetime
    updated_at: datetime


class ResumeListResponse(BaseModel):
    items: list[ResumeResponse]
    total: int = Field(ge=0)
