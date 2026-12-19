"""create skills knowledge base and normalized_resumes

Revision ID: 005_skills_normalized_resumes
Revises: 004_create_structured_resumes
Create Date: 2026-09-13

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "005_skills_normalized_resumes"
down_revision: Union[str, None] = "004_create_structured_resumes"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "skills",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=150), nullable=False),
        sa.Column("normalized_key", sa.String(length=150), nullable=False),
        sa.Column("category", sa.String(length=100), nullable=True),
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
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
        sa.UniqueConstraint("normalized_key"),
    )
    op.create_index(op.f("ix_skills_name"), "skills", ["name"], unique=True)
    op.create_index(op.f("ix_skills_normalized_key"), "skills", ["normalized_key"], unique=True)

    op.create_table(
        "skill_aliases",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("skill_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("alias", sa.String(length=150), nullable=False),
        sa.Column("normalized_key", sa.String(length=150), nullable=False),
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
        sa.ForeignKeyConstraint(["skill_id"], ["skills.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("normalized_key", name="uq_skill_aliases_normalized_key"),
    )
    op.create_index(op.f("ix_skill_aliases_skill_id"), "skill_aliases", ["skill_id"], unique=False)
    op.create_index(
        op.f("ix_skill_aliases_normalized_key"),
        "skill_aliases",
        ["normalized_key"],
        unique=False,
    )

    op.create_table(
        "skill_relationships",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("source_skill_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("target_skill_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("relation_type", sa.String(length=50), nullable=False),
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
        sa.ForeignKeyConstraint(["source_skill_id"], ["skills.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["target_skill_id"], ["skills.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "source_skill_id",
            "target_skill_id",
            "relation_type",
            name="uq_skill_relationship",
        ),
    )
    op.create_index(
        op.f("ix_skill_relationships_source_skill_id"),
        "skill_relationships",
        ["source_skill_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_skill_relationships_target_skill_id"),
        "skill_relationships",
        ["target_skill_id"],
        unique=False,
    )

    op.create_table(
        "normalized_resumes",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("resume_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("data", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("skill_resolutions", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("unresolved_skills", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("normalization_version", sa.String(length=50), nullable=False),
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
        sa.ForeignKeyConstraint(["resume_id"], ["resumes.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("resume_id"),
    )
    op.create_index(
        op.f("ix_normalized_resumes_resume_id"),
        "normalized_resumes",
        ["resume_id"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_normalized_resumes_resume_id"), table_name="normalized_resumes")
    op.drop_table("normalized_resumes")
    op.drop_index(op.f("ix_skill_relationships_target_skill_id"), table_name="skill_relationships")
    op.drop_index(op.f("ix_skill_relationships_source_skill_id"), table_name="skill_relationships")
    op.drop_table("skill_relationships")
    op.drop_index(op.f("ix_skill_aliases_normalized_key"), table_name="skill_aliases")
    op.drop_index(op.f("ix_skill_aliases_skill_id"), table_name="skill_aliases")
    op.drop_table("skill_aliases")
    op.drop_index(op.f("ix_skills_normalized_key"), table_name="skills")
    op.drop_index(op.f("ix_skills_name"), table_name="skills")
    op.drop_table("skills")
