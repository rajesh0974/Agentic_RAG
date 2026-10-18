"""limit users to Campus-IQ roles

Revision ID: 20261018_02
Revises: 20261018_01
Create Date: 2026-10-18
"""
from alembic import op

revision = "20261018_02"
down_revision = "20261018_01"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_check_constraint(
        "ck_users_role",
        "users",
        "role IN ('student', 'faculty', 'class_coordinator', 'hod', 'admin')",
    )


def downgrade() -> None:
    op.drop_constraint("ck_users_role", "users", type_="check")
