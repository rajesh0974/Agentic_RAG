"""Add notification devices and index class notices for scoped full-text retrieval."""
from alembic import op
import sqlalchemy as sa

revision = "20261202_07"
down_revision = "20261202_06"
branch_labels = depends_on = None


def upgrade():
    op.create_table("push_devices", sa.Column("token", sa.String(4096), primary_key=True),
                    sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
                    sa.Column("session_id", sa.String(64), nullable=False))
    op.create_index("ix_notice_search", "notices", [sa.text("to_tsvector('simple'::regconfig, title || ' ' || body)")], postgresql_using="gin")


def downgrade():
    op.drop_index("ix_notice_search", table_name="notices")
    op.drop_table("push_devices")

