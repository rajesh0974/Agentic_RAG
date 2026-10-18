"""add class assignments and scoped notices

Revision ID: 20261018_03
Revises: 20261018_02
Create Date: 2026-10-18
"""
from alembic import op
import sqlalchemy as sa

revision = "20261018_03"
down_revision = "20261018_02"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("users", sa.Column("class_assignment", sa.String(length=100), nullable=True))
    op.create_table(
        "notices",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("college", sa.String(length=200), nullable=False),
        sa.Column("department", sa.String(length=100), nullable=False),
        sa.Column("class_assignment", sa.String(length=100), nullable=False),
        sa.Column("created_by", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
    )
    op.create_index("ix_notices_college", "notices", ["college"])
    op.create_index("ix_notices_department", "notices", ["department"])
    op.create_index("ix_notices_class_assignment", "notices", ["class_assignment"])


def downgrade() -> None:
    op.drop_index("ix_notices_class_assignment", table_name="notices")
    op.drop_index("ix_notices_department", table_name="notices")
    op.drop_index("ix_notices_college", table_name="notices")
    op.drop_table("notices")
    op.drop_column("users", "class_assignment")
