"""add document filters for rag chunks

Revision ID: 20261019_05
Revises: 20261019_04
Create Date: 2026-10-19
"""
from alembic import op
import sqlalchemy as sa

revision = "20261019_05"
down_revision = "20261019_04"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("document_chunks", sa.Column("regulation", sa.String(length=150), nullable=True))
    op.add_column("document_chunks", sa.Column("academic_year", sa.String(length=30), nullable=True))
    op.add_column("document_chunks", sa.Column("department", sa.String(length=100), nullable=True))
    op.add_column("document_chunks", sa.Column("college", sa.String(length=200), nullable=True))
    op.create_index("ix_document_chunks_regulation", "document_chunks", ["regulation"])
    op.create_index("ix_document_chunks_academic_year", "document_chunks", ["academic_year"])
    op.create_index("ix_document_chunks_department", "document_chunks", ["department"])
    op.create_index("ix_document_chunks_college", "document_chunks", ["college"])


def downgrade() -> None:
    op.drop_index("ix_document_chunks_college", table_name="document_chunks")
    op.drop_index("ix_document_chunks_department", table_name="document_chunks")
    op.drop_index("ix_document_chunks_academic_year", table_name="document_chunks")
    op.drop_index("ix_document_chunks_regulation", table_name="document_chunks")
    op.drop_column("document_chunks", "college")
    op.drop_column("document_chunks", "department")
    op.drop_column("document_chunks", "academic_year")
    op.drop_column("document_chunks", "regulation")
