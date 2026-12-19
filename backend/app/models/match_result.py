import uuid
from typing import Any

from sqlalchemy import Float, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class MatchResult(Base):
    """Persisted candidate↔job match after retrieval, scoring, and optional explanation."""

    __tablename__ = "match_results"
    __table_args__ = (
        UniqueConstraint("candidate_id", "job_id", name="uq_match_results_candidate_job"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    candidate_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("candidates.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    job_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("jobs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    match_score: Mapped[float] = mapped_column(Float, nullable=False)
    rank: Mapped[int] = mapped_column(Integer, nullable=False)
    features: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    breakdown: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    scoring_config_version: Mapped[str] = mapped_column(String(50), nullable=False)
    retrieval_distance: Mapped[float | None] = mapped_column(Float, nullable=True)

    # LLM #3 output (nullable when explanation was skipped)
    explanation: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    explanation_model: Mapped[str | None] = mapped_column(String(100), nullable=True)
    explanation_prompt_version: Mapped[str | None] = mapped_column(String(50), nullable=True)
