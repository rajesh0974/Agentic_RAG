"""Add campus sessions and workspace records."""
from alembic import op
import sqlalchemy as sa

revision = "20261202_06"
down_revision = "20261019_05"
branch_labels = depends_on = None


def upgrade():
    op.add_column("users", sa.Column("must_change_password", sa.Boolean(), nullable=False, server_default="false"))
    op.create_table("source_files", sa.Column("document_hash", sa.String(64), primary_key=True),
                    sa.Column("content", sa.LargeBinary(), nullable=False))
    op.create_table("auth_keys", sa.Column("digest", sa.String(64), primary_key=True),
                    sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
                    sa.Column("purpose", sa.String(16), nullable=False),
                    sa.Column("expires", sa.DateTime(timezone=True), nullable=False))
    op.create_table("login_limits", sa.Column("key", sa.String(64), primary_key=True),
                    sa.Column("attempts", sa.Integer(), nullable=False),
                    sa.Column("expires", sa.DateTime(timezone=True), nullable=False))
    op.create_table("workspace_entries", sa.Column("id", sa.Integer(), primary_key=True),
                    sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
                    sa.Column("kind", sa.String(20), nullable=False), sa.Column("data", sa.JSON(), nullable=False),
                    sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False))
    op.create_index("ix_entries_owner_kind", "workspace_entries", ["user_id", "kind"])


def downgrade():
    op.drop_table("source_files")
    op.drop_table("workspace_entries")
    op.drop_table("login_limits")
    op.drop_table("auth_keys")
    op.drop_column("users", "must_change_password")

