import uuid
from typing import Any

from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class NormalizedResume(Base):
    """Structured resume after skill/entity canonicalization."""

    __tablename__ = "normalized_resumes"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    resume_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("resumes.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )

    # Full structured payload with canonical skill names
    data: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    # Per-skill resolution details for debugging / Step 7
    skill_resolutions: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, nullable=False)
    unresolved_skills: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)
    normalization_version: Mapped[str] = mapped_column(String(50), nullable=False)
