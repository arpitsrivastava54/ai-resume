"""add explanation columns to match_results

Revision ID: 011_add_match_explanations
Revises: 010_create_match_results
Create Date: 2026-09-13

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "011_add_match_explanations"
down_revision: Union[str, None] = "010_create_match_results"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "match_results",
        sa.Column("explanation", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )
    op.add_column(
        "match_results",
        sa.Column("explanation_model", sa.String(length=100), nullable=True),
    )
    op.add_column(
        "match_results",
        sa.Column("explanation_prompt_version", sa.String(length=50), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("match_results", "explanation_prompt_version")
    op.drop_column("match_results", "explanation_model")
    op.drop_column("match_results", "explanation")
