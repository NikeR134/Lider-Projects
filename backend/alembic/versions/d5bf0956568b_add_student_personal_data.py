"""add student personal data

Revision ID: d5bf0956568b
Revises: 0001_initial
Create Date: 2026-08-17
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "d5bf0956568b"
down_revision: Union[str, Sequence[str], None] = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "student_personal_data",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("birth_date", sa.Date(), nullable=True),
        sa.Column("snils", sa.String(length=20), nullable=True),
        sa.Column("document_type", sa.String(length=50), nullable=True),
        sa.Column("document_series", sa.String(length=20), nullable=True),
        sa.Column("document_number", sa.String(length=50), nullable=True),
        sa.Column("document_issued_by", sa.Text(), nullable=True),
        sa.Column("document_issue_date", sa.Date(), nullable=True),
        sa.Column("parent_full_name", sa.String(length=200), nullable=True),
        sa.Column("parent_relation", sa.String(length=50), nullable=True),
        sa.Column("parent_phone", sa.String(length=30), nullable=True),
        sa.Column("parent_email", sa.String(length=150), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["student_id"],
            ["students.id"],
            ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("student_id")
    )

    op.create_index(
        "ix_student_personal_data_student_id",
        "student_personal_data",
        ["student_id"],
        unique=False
    )


def downgrade() -> None:
    op.drop_index(
        "ix_student_personal_data_student_id",
        table_name="student_personal_data"
    )
    op.drop_table("student_personal_data")
