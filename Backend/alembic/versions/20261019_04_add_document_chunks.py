"""add pgvector document chunks

Revision ID: 20261019_04
Revises: 20261018_03
Create Date: 2026-10-19
"""
from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector

revision = "20261019_04"
down_revision = "20261018_03"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.create_table(
        "document_chunks",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("source", sa.Text(), nullable=False),
        sa.Column("page_number", sa.Integer(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("embedding", Vector(384), nullable=False),
        sa.Column("document_hash", sa.String(length=64), nullable=False),
        sa.Column("chunk_index", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.UniqueConstraint("document_hash", "chunk_index", name="uq_document_chunks_hash_index"),
    )
    op.create_index("ix_document_chunks_document_hash", "document_chunks", ["document_hash"])


def downgrade() -> None:
    op.drop_index("ix_document_chunks_document_hash", table_name="document_chunks")
    op.drop_table("document_chunks")
