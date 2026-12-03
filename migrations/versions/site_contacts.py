"""Add editable site contacts.

Revision ID: 20261203_01
Revises: 20261202_01
Create Date: 2026-12-03
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20261203_01"
down_revision: str | Sequence[str] | None = "20261202_01"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "site_contacts",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("phone", sa.String(length=32), nullable=False),
        sa.Column("telegram_username", sa.String(length=32), nullable=False),
        sa.Column("instagram_url", sa.String(length=500), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    contacts = sa.table(
        "site_contacts",
        sa.column("id", sa.Integer()),
        sa.column("phone", sa.String()),
        sa.column("telegram_username", sa.String()),
        sa.column("instagram_url", sa.String()),
        sa.column("version", sa.Integer()),
    )
    op.bulk_insert(
        contacts,
        [
            {
                "id": 1,
                "phone": "+375291730180",
                "telegram_username": "igortv21",
                "instagram_url": "https://www.instagram.com/himchistkadivana_minsk",
                "version": 1,
            }
        ],
    )


def downgrade() -> None:
    op.drop_table("site_contacts")
