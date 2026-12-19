"""add resume parse fields

Revision ID: 003_add_resume_parse_fields
Revises: 002_create_media_and_resumes
Create Date: 2026-09-13

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "003_add_resume_parse_fields"
down_revision: Union[str, None] = "002_create_media_and_resumes"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("resumes", sa.Column("raw_text", sa.Text(), nullable=True))
    op.add_column("resumes", sa.Column("parser_version", sa.String(length=50), nullable=True))
    op.add_column(
        "resumes",
        sa.Column("parse_metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("resumes", "parse_metadata")
    op.drop_column("resumes", "parser_version")
    op.drop_column("resumes", "raw_text")
