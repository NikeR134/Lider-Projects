from alembic import op
import sqlalchemy as sa


revision = "08c461ff2215"
down_revision = "7a8c9d"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "projects",
        sa.Column("result_place", sa.Integer(), nullable=True)
    )


def downgrade():
    op.drop_column(
        "projects",
        "result_place"
    )
