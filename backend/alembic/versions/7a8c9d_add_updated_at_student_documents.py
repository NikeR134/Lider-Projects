"""add updated_at to student documents

Revision ID: 7a8c9d
Revises: f47ff5e39c4e
Create Date: 2026-08-17
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "7a8c9d"
down_revision: Union[str, Sequence[str], None] = "f47ff5e39c4e"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "student_documents",
        sa.Column(
            "updated_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.func.now()
        )
    )


def downgrade() -> None:
    op.drop_column(
        "student_documents",
        "updated_at"
    )
