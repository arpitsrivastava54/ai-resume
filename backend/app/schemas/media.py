from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

from app.enums import StorageProvider


class MediaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    uploaded_by: UUID | None = None
    provider: StorageProvider
    original_filename: str
    content_type: str
    file_size_bytes: int
    public_url: HttpUrl | str
    provider_key: str
    provider_metadata: dict[str, Any] | None = None
    created_at: datetime
    updated_at: datetime


class MediaListResponse(BaseModel):
    items: list[MediaResponse]
    total: int = Field(ge=0)
