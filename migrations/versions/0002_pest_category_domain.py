"""Add snapshot domain and optional pest category (D-25); existing v1 rows stay unchanged.

Revision ID: 0002_pest_category_domain
Revises: 0001_reviewed_knowledge
"""

import sqlalchemy as sa
from alembic import op

revision = "0002_pest_category_domain"
down_revision = "0001_reviewed_knowledge"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # server_default backfills existing snapshots (l04-2026-11-08-v1) with their original domain.
    op.add_column(
        "knowledge_snapshots",
        sa.Column("domain", sa.String(40), nullable=False, server_default="tomato_pests"),
    )
    op.add_column("knowledge_pests", sa.Column("category", sa.String(16)))
    op.create_check_constraint(
        "pest_category_values", "knowledge_pests", "category IN ('hama', 'penyakit')"
    )


def downgrade() -> None:
    # A destructive downgrade would delete reviewed knowledge and consultation records.
    raise RuntimeError("Irreversible migration: restore from a controlled backup instead")
