"""enable pgvector and create embedding tables

Revision ID: 009_create_embeddings
Revises: 008_jobs_and_job_profiles
Create Date: 2026-09-13

"""

from typing import Sequence, Union

from alembic import op

revision: str = "009_create_embeddings"
down_revision: Union[str, None] = "008_jobs_and_job_profiles"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    op.execute(
        """
        CREATE TABLE candidate_embeddings (
            id UUID PRIMARY KEY,
            candidate_id UUID NOT NULL UNIQUE REFERENCES candidates(id) ON DELETE CASCADE,
            source_resume_id UUID REFERENCES resumes(id) ON DELETE SET NULL,
            profile_embedding vector(1536) NOT NULL,
            skills_embedding vector(1536) NOT NULL,
            profile_text TEXT NOT NULL,
            skills_text TEXT NOT NULL,
            content_hash VARCHAR(64) NOT NULL,
            model_used VARCHAR(100) NOT NULL,
            dimensions INTEGER NOT NULL DEFAULT 1536,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.create_index(
        "ix_candidate_embeddings_candidate_id",
        "candidate_embeddings",
        ["candidate_id"],
        unique=True,
    )
    op.create_index(
        "ix_candidate_embeddings_content_hash",
        "candidate_embeddings",
        ["content_hash"],
        unique=False,
    )

    op.execute(
        """
        CREATE TABLE job_embeddings (
            id UUID PRIMARY KEY,
            job_id UUID NOT NULL UNIQUE REFERENCES jobs(id) ON DELETE CASCADE,
            job_embedding vector(1536) NOT NULL,
            skills_embedding vector(1536) NOT NULL,
            job_text TEXT NOT NULL,
            skills_text TEXT NOT NULL,
            content_hash VARCHAR(64) NOT NULL,
            model_used VARCHAR(100) NOT NULL,
            dimensions INTEGER NOT NULL DEFAULT 1536,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.create_index("ix_job_embeddings_job_id", "job_embeddings", ["job_id"], unique=True)
    op.create_index(
        "ix_job_embeddings_content_hash",
        "job_embeddings",
        ["content_hash"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_job_embeddings_content_hash", table_name="job_embeddings")
    op.drop_index("ix_job_embeddings_job_id", table_name="job_embeddings")
    op.execute("DROP TABLE IF EXISTS job_embeddings")
    op.drop_index("ix_candidate_embeddings_content_hash", table_name="candidate_embeddings")
    op.drop_index("ix_candidate_embeddings_candidate_id", table_name="candidate_embeddings")
    op.execute("DROP TABLE IF EXISTS candidate_embeddings")
