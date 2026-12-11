from enum import Enum

# --- Candidate preferences ---


class WorkMode(str, Enum):
    REMOTE = "remote"
    HYBRID = "hybrid"
    ONSITE = "onsite"


class ExperienceLevel(str, Enum):
    INTERN = "intern"
    ENTRY = "entry"
    MID = "mid"
    SENIOR = "senior"
    LEAD = "lead"


# --- Media / storage ---


class StorageProvider(str, Enum):
    CLOUDINARY = "cloudinary"
    S3 = "s3"


# --- Resume ---


class ResumeStatus(str, Enum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"


class ResumeFileType(str, Enum):
    PDF = "pdf"
    DOCX = "docx"
