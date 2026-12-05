"""Add editable Yandex Maps links.

Revision ID: 20261204_02
Revises: 20261204_01
Create Date: 2026-12-04
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20261204_02"
down_revision: str | Sequence[str] | None = "20261204_01"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "site_contacts",
        sa.Column(
            "yandex_maps_url",
            sa.String(length=500),
            nullable=False,
            server_default="https://yandex.by/maps/",
        ),
    )
    op.add_column(
        "site_contacts",
        sa.Column(
            "yandex_reviews_url",
            sa.String(length=500),
            nullable=False,
            server_default="https://yandex.by/maps/",
        ),
    )


def downgrade() -> None:
    op.drop_column("site_contacts", "yandex_reviews_url")
    op.drop_column("site_contacts", "yandex_maps_url")
