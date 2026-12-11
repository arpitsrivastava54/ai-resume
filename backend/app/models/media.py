import uuid
from typing import Any

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Media(Base):
    """Generic file record. Provider-specific details live in provider_key / provider_metadata."""

    __tablename__ = "media"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    uploaded_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("candidates.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    provider: Mapped[str] = mapped_column(String(50), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    content_type: Mapped[str] = mapped_column(String(100), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)

    # Public URL — same concept across Cloudinary, S3, etc.
    public_url: Mapped[str] = mapped_column(Text, nullable=False)

    # Provider object key (Cloudinary public_id, S3 object key, etc.)
    provider_key: Mapped[str] = mapped_column(String(512), nullable=False)

    # Extra provider fields: bucket, region, folder, resource_type, ...
    provider_metadata: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
