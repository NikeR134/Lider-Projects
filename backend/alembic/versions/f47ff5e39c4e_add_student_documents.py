"""add student documents

Revision ID: f47ff5e39c4e
Revises: d5bf0956568b
Create Date: 2026-08-17
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "f47ff5e39c4e"
down_revision: Union[str, Sequence[str], None] = "d5bf0956568b"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "student_documents",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("original_name", sa.String(length=300), nullable=False),
        sa.Column("stored_name", sa.String(length=300), nullable=False),
        sa.Column("mime_type", sa.String(length=150), nullable=True),
        sa.Column("size", sa.Integer(), nullable=False),
        sa.Column("uploaded_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["student_id"],
            ["students.id"],
            ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("stored_name")
    )

    op.create_index(
        "ix_student_documents_student_id",
        "student_documents",
        ["student_id"],
        unique=False
    )


def downgrade() -> None:
    op.drop_index(
        "ix_student_documents_student_id",
        table_name="student_documents"
    )
    op.drop_table("student_documents")
