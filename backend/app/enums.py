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


# --- Skill knowledge base ---


class SkillRelationType(str, Enum):
    BUILT_ON = "built_on"
    RELATED_TO = "related_to"
    SPECIALIZATION_OF = "specialization_of"


class SkillMatchType(str, Enum):
    EXACT = "exact"
    ALIAS = "alias"
    FUZZY = "fuzzy"
    CREATED = "created"
    UNRESOLVED = "unresolved"


# --- Jobs ---


class JobStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"


class JobSource(str, Enum):
    USER_PASTE = "user_paste"
    ADMIN_IMPORT = "admin_import"
    JOB_BOARD = "job_board"
    PARTNER_FEED = "partner_feed"
    INTERNAL = "internal"
