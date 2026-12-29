
"""add embedding column to document chunks

Revision ID: 798a9bfeadd4
Revises: b2383c014798
"""

from collections.abc import Sequence

import sqlalchemy as sa
from pgvector.sqlalchemy import Vector

from alembic import op

revision: str = "798a9bfeadd4"
down_revision: str | Sequence[str] | None = "b2383c014798"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    if op.get_bind().dialect.name == "postgresql":
        embedding_type = Vector(384)
    else:
        embedding_type = sa.JSON()

    op.add_column(
        "document_chunks",
        sa.Column("embedding", embedding_type, nullable=True),
    )


def downgrade() -> None:
    op.drop_column("document_chunks", "embedding")
