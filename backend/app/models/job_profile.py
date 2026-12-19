import uuid
from typing import Any

from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class JobProfile(Base):
    """Normalized job requirements contract for matching."""

    __tablename__ = "job_profiles"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    job_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("jobs.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )

    data: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    skill_resolutions: Mapped[list[Any]] = mapped_column(JSONB, nullable=False, default=list)
    unresolved_skills: Mapped[list[Any]] = mapped_column(JSONB, nullable=False, default=list)

    model_used: Mapped[str] = mapped_column(String(100), nullable=False)
    prompt_version: Mapped[str] = mapped_column(String(50), nullable=False)
    schema_version: Mapped[str] = mapped_column(String(50), nullable=False)
    normalization_version: Mapped[str] = mapped_column(String(50), nullable=False)
