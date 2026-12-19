from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CandidateEmbeddingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    candidate_id: UUID
    source_resume_id: UUID | None = None
    profile_text: str
    skills_text: str
    content_hash: str
    model_used: str
    dimensions: int
    has_profile_embedding: bool = True
    has_skills_embedding: bool = True
    created_at: datetime
    updated_at: datetime


class JobEmbeddingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    job_id: UUID
    job_text: str
    skills_text: str
    content_hash: str
    model_used: str
    dimensions: int
    has_job_embedding: bool = True
    has_skills_embedding: bool = True
    created_at: datetime
    updated_at: datetime


class EmbeddingStatusResponse(BaseModel):
    candidate_id: UUID | None = None
    job_id: UUID | None = None
    ready: bool
    message: str = Field(default="")
