"""Add editable process video.

Revision ID: 20261204_03
Revises: 20261204_02
Create Date: 2026-12-04
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20261204_03"
down_revision: str | Sequence[str] | None = "20261204_02"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "site_images",
        sa.Column(
            "media_type",
            sa.String(length=20),
            nullable=False,
            server_default="image",
        ),
    )
    media = sa.table(
        "site_images",
        sa.column("key", sa.String()),
        sa.column("title", sa.String()),
        sa.column("group_name", sa.String()),
        sa.column("media_type", sa.String()),
        sa.column("alt", sa.String()),
        sa.column("mobile_url", sa.String()),
        sa.column("mobile_width", sa.Integer()),
        sa.column("tablet_url", sa.String()),
        sa.column("tablet_width", sa.Integer()),
        sa.column("desktop_url", sa.String()),
        sa.column("desktop_width", sa.Integer()),
        sa.column("sort_order", sa.Integer()),
    )
    op.bulk_insert(
        media,
        [
            {
                "key": "hero_process_video",
                "title": "Видео процесса",
                "group_name": "Основные",
                "media_type": "video",
                "alt": "Процесс химчистки мебели",
                "mobile_url": "/assets/hero-process-540.mp4",
                "mobile_width": 0,
                "tablet_url": "/assets/hero-process-540.mp4",
                "tablet_width": 0,
                "desktop_url": "/assets/hero-process-540.mp4",
                "desktop_width": 0,
                "sort_order": 1,
            }
        ],
    )


def downgrade() -> None:
    op.execute(
        sa.text("DELETE FROM site_images WHERE key = 'hero_process_video'")
    )
    op.drop_column("site_images", "media_type")
