"""Extract readable text from resume files. Does not score or structure the resume."""

from dataclasses import dataclass, field
from io import BytesIO
import re

import fitz  # PyMuPDF
from docx import Document

from app.core.exceptions import ProcessingError, ValidationAppError
from app.enums import ResumeFileType

PARSER_VERSION = "1.0.0"

# Common resume section headers — used only as optional hints, not as ground truth
_SECTION_PATTERNS = [
    ("summary", re.compile(r"^\s*(professional\s+)?summary|profile|objective\s*$", re.I)),
    ("experience", re.compile(r"^\s*(work\s+)?experience|employment(\s+history)?\s*$", re.I)),
    ("education", re.compile(r"^\s*education|academic\s*$", re.I)),
    ("skills", re.compile(r"^\s*(technical\s+)?skills|technologies|tech\s+stack\s*$", re.I)),
    ("projects", re.compile(r"^\s*projects?\s*$", re.I)),
    ("certifications", re.compile(r"^\s*certifications?\s*$", re.I)),
    ("achievements", re.compile(r"^\s*achievements?|awards?\s*$", re.I)),
]


@dataclass(frozen=True)
class ParseResult:
    raw_text: str
    page_count: int
    section_hints: list[str] = field(default_factory=list)
    parser_version: str = PARSER_VERSION


def parse_resume_bytes(*, file_bytes: bytes, file_type: ResumeFileType) -> ParseResult:
    if not file_bytes:
        raise ValidationAppError("Cannot parse an empty file")

    if file_type == ResumeFileType.PDF:
        return _parse_pdf(file_bytes)
    if file_type == ResumeFileType.DOCX:
        return _parse_docx(file_bytes)

    raise ValidationAppError(
        "Unsupported file type for parsing",
        details={"file_type": file_type},
    )


def _parse_pdf(file_bytes: bytes) -> ParseResult:
    try:
        document = fitz.open(stream=file_bytes, filetype="pdf")
    except Exception as exc:
        raise ProcessingError(
            "Failed to open PDF",
            details={"reason": str(exc)},
        ) from exc

    try:
        pages: list[str] = []
        for page in document:
            # Preserve reading order; strip trailing whitespace per page
            text = page.get_text("text") or ""
            pages.append(text.rstrip())
        raw_text = _normalize_text("\n\n".join(pages))
        page_count = document.page_count
    finally:
        document.close()

    if not raw_text.strip():
        raise ProcessingError("PDF contained no extractable text")

    return ParseResult(
        raw_text=raw_text,
        page_count=page_count,
        section_hints=_detect_section_hints(raw_text),
    )


def _parse_docx(file_bytes: bytes) -> ParseResult:
    try:
        document = Document(BytesIO(file_bytes))
    except Exception as exc:
        raise ProcessingError(
            "Failed to open DOCX",
            details={"reason": str(exc)},
        ) from exc

    paragraphs = [p.text.strip() for p in document.paragraphs if p.text and p.text.strip()]

    # Tables often hold skills / contact info — append cell text after paragraphs
    for table in document.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells if cell.text and cell.text.strip()]
            if cells:
                paragraphs.append(" | ".join(cells))

    raw_text = _normalize_text("\n".join(paragraphs))
    if not raw_text.strip():
        raise ProcessingError("DOCX contained no extractable text")

    return ParseResult(
        raw_text=raw_text,
        page_count=1,
        section_hints=_detect_section_hints(raw_text),
    )


def _normalize_text(text: str) -> str:
    # Collapse excessive blank lines while keeping paragraph breaks
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _detect_section_hints(raw_text: str) -> list[str]:
    found: list[str] = []
    for line in raw_text.splitlines():
        stripped = line.strip()
        if not stripped or len(stripped) > 60:
            continue
        for name, pattern in _SECTION_PATTERNS:
            if name not in found and pattern.match(stripped):
                found.append(name)
    return found
