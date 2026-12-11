from dataclasses import dataclass

from app.core.config import get_settings
from app.core.exceptions import ValidationAppError
from app.enums import ResumeFileType

# Magic-byte signatures for supported resume formats
_PDF_MAGIC = b"%PDF"
_ZIP_MAGIC = b"PK\x03\x04"

_ALLOWED_CONTENT_TYPES = {
    ResumeFileType.PDF: {
        "application/pdf",
        "application/x-pdf",
    },
    ResumeFileType.DOCX: {
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/zip",
        "application/octet-stream",
    },
}


@dataclass(frozen=True)
class ValidatedFile:
    filename: str
    content_type: str
    size_bytes: int
    content: bytes


@dataclass(frozen=True)
class ValidatedResumeFile(ValidatedFile):
    file_type: ResumeFileType


def _extension_of(filename: str) -> str:
    if "." not in filename:
        return ""
    return filename.rsplit(".", 1)[-1].lower().strip()


def _normalize_content_type(
    *,
    file_type: ResumeFileType | None,
    content_type: str | None,
) -> str:
    normalized = (content_type or "").split(";")[0].strip().lower()
    if file_type == ResumeFileType.PDF:
        return normalized or "application/pdf"
    if file_type == ResumeFileType.DOCX:
        return normalized or (
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
    return normalized or "application/octet-stream"


def validate_file_upload(
    *,
    filename: str,
    content_type: str | None,
    content: bytes,
) -> ValidatedFile:
    """Basic checks for any media upload."""
    if not filename or not filename.strip():
        raise ValidationAppError("Filename is required")

    if not content:
        raise ValidationAppError("Uploaded file is empty")

    settings = get_settings()
    max_bytes = settings.media_max_file_size_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise ValidationAppError(
            f"File exceeds maximum size of {settings.media_max_file_size_mb} MB",
            details={"size_bytes": len(content), "max_bytes": max_bytes},
        )

    return ValidatedFile(
        filename=filename.strip(),
        content_type=_normalize_content_type(file_type=None, content_type=content_type),
        size_bytes=len(content),
        content=content,
    )


def _detect_resume_file_type(filename: str, content: bytes) -> ResumeFileType:
    ext = _extension_of(filename)

    if content.startswith(_PDF_MAGIC):
        if ext and ext != ResumeFileType.PDF.value:
            raise ValidationAppError(
                "File content is PDF but extension does not match",
                details={"filename": filename},
            )
        return ResumeFileType.PDF

    if content.startswith(_ZIP_MAGIC):
        if ext != ResumeFileType.DOCX.value:
            raise ValidationAppError(
                "Only .docx Word files are accepted (not .doc or other archives)",
                details={"filename": filename},
            )
        return ResumeFileType.DOCX

    raise ValidationAppError(
        "Unsupported file content. Upload a PDF or DOCX resume.",
        details={"filename": filename},
    )


def validate_resume_file(
    *,
    filename: str,
    content_type: str | None,
    content: bytes,
) -> ValidatedResumeFile:
    """Stricter validation when linking a media file to a resume."""
    base = validate_file_upload(
        filename=filename,
        content_type=content_type,
        content=content,
    )
    file_type = _detect_resume_file_type(base.filename, base.content)
    normalized_content_type = _normalize_content_type(
        file_type=file_type,
        content_type=content_type,
    )

    allowed = _ALLOWED_CONTENT_TYPES[file_type]
    if content_type and normalized_content_type not in allowed:
        normalized_content_type = _normalize_content_type(
            file_type=file_type,
            content_type=None,
        )

    return ValidatedResumeFile(
        filename=base.filename,
        content_type=normalized_content_type,
        size_bytes=base.size_bytes,
        content=base.content,
        file_type=file_type,
    )
