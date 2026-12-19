"""create match_results table

Revision ID: 010_create_match_results
Revises: 009_create_embeddings
Create Date: 2026-09-13

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "010_create_match_results"
down_revision: Union[str, None] = "009_create_embeddings"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "match_results",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("candidate_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("job_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("match_score", sa.Float(), nullable=False),
        sa.Column("rank", sa.Integer(), nullable=False),
        sa.Column("features", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("breakdown", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("scoring_config_version", sa.String(length=50), nullable=False),
        sa.Column("retrieval_distance", sa.Float(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["candidate_id"], ["candidates.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["job_id"], ["jobs.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("candidate_id", "job_id", name="uq_match_results_candidate_job"),
    )
    op.create_index(
        op.f("ix_match_results_candidate_id"),
        "match_results",
        ["candidate_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_match_results_job_id"),
        "match_results",
        ["job_id"],
        unique=False,
    )
    op.create_index(
        "ix_match_results_candidate_rank",
        "match_results",
        ["candidate_id", "rank"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_match_results_candidate_rank", table_name="match_results")
    op.drop_index(op.f("ix_match_results_job_id"), table_name="match_results")
    op.drop_index(op.f("ix_match_results_candidate_id"), table_name="match_results")
    op.drop_table("match_results")
