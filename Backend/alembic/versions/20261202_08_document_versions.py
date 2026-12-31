"""Track superseded versions without losing citation provenance."""
from alembic import op
import sqlalchemy as sa

revision = "20261202_08"
down_revision = "20261202_07"
branch_labels = depends_on = None


def upgrade():
    op.create_table("superseded_documents", sa.Column("document_hash", sa.String(64), primary_key=True),
                    sa.Column("replacement_hash", sa.String(64), nullable=False))


def downgrade():
    op.drop_table("superseded_documents")

