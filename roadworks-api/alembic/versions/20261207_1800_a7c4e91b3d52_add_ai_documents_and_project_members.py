"""add project members and AI document tables

Adds ``project_members`` (project-level authorization) and the AI document tables
(``ai_documents``, ``ai_document_chunks`` with a pgvector embedding column).

``CREATE EXTENSION IF NOT EXISTS vector`` is non-destructive but needs a PostgreSQL
build that ships pgvector (e.g. the ``pgvector/pgvector`` image) and sufficient
privileges. The downgrade removes only the objects created here and intentionally
leaves the extension installed.

Revision ID: a7c4e91b3d52
Revises: d2fa37494fac
Create Date: 2026-12-07 18:00:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from pgvector.sqlalchemy import Vector

# revision identifiers, used by Alembic.
revision: str = "a7c4e91b3d52"
down_revision: Union[str, None] = "d2fa37494fac"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

EMBEDDING_DIMENSIONS = 1536

ENUMS = {
    "project_access_level_enum": ("VIEWER", "EDITOR"),
    "document_status_enum": ("PENDING", "PROCESSING", "READY", "FAILED"),
}


def _enum(name: str) -> postgresql.ENUM:
    return postgresql.ENUM(*ENUMS[name], name=name, create_type=False)


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    bind = op.get_bind()
    for name, labels in ENUMS.items():
        postgresql.ENUM(*labels, name=name).create(bind, checkfirst=False)

    op.create_table(
        "project_members",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("project_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("access_level", _enum("project_access_level_enum"), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("project_id", "user_id", name="uq_project_members_project_user"),
    )
    op.create_index("ix_project_members_id", "project_members", ["id"])
    op.create_index("ix_project_members_project_id", "project_members", ["project_id"])
    op.create_index("ix_project_members_user_id", "project_members", ["user_id"])

    op.create_table(
        "ai_documents",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("project_id", sa.Integer(), nullable=False),
        sa.Column("uploaded_by", sa.Integer(), nullable=False),
        sa.Column("original_filename", sa.String(length=255), nullable=False),
        sa.Column("stored_filename", sa.String(length=100), nullable=False),
        sa.Column("content_type", sa.String(length=100), nullable=False),
        sa.Column("size_bytes", sa.BigInteger(), nullable=False),
        sa.Column("sha256", sa.String(length=64), nullable=False),
        sa.Column("status", _enum("document_status_enum"), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("chunk_count", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.Column("processed_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"]),
        sa.ForeignKeyConstraint(["uploaded_by"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("stored_filename"),
        sa.UniqueConstraint("project_id", "sha256", name="uq_ai_documents_project_sha256"),
    )
    op.create_index("ix_ai_documents_id", "ai_documents", ["id"])
    op.create_index("ix_ai_documents_project_id", "ai_documents", ["project_id"])
    op.create_index("ix_ai_documents_uploaded_by", "ai_documents", ["uploaded_by"])
    op.create_index("ix_ai_documents_status", "ai_documents", ["status"])

    op.create_table(
        "ai_document_chunks",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("document_id", sa.Integer(), nullable=False),
        sa.Column("project_id", sa.Integer(), nullable=False),
        sa.Column("chunk_index", sa.Integer(), nullable=False),
        sa.Column("page_number", sa.Integer(), nullable=True),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("embedding", Vector(EMBEDDING_DIMENSIONS), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["document_id"], ["ai_documents.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("document_id", "chunk_index", name="uq_ai_document_chunks_document_index"),
    )
    op.create_index("ix_ai_document_chunks_id", "ai_document_chunks", ["id"])
    op.create_index("ix_ai_document_chunks_document_id", "ai_document_chunks", ["document_id"])
    op.create_index("ix_ai_document_chunks_project_id", "ai_document_chunks", ["project_id"])
    op.create_index(
        "ix_ai_document_chunks_embedding_hnsw",
        "ai_document_chunks",
        ["embedding"],
        postgresql_using="hnsw",
        postgresql_with={"m": 16, "ef_construction": 64},
        postgresql_ops={"embedding": "vector_cosine_ops"},
    )


def downgrade() -> None:
    # Dropping a table also drops its indexes, constraints and OWNED BY sequences.
    op.drop_table("ai_document_chunks")
    op.drop_table("ai_documents")
    op.drop_table("project_members")

    bind = op.get_bind()
    for name in reversed(list(ENUMS)):
        postgresql.ENUM(name=name).drop(bind, checkfirst=False)
