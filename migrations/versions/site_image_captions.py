"""Add editable captions to before/after cards.

Revision ID: 20261204_05
Revises: 20261204_04
Create Date: 2026-12-04
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20261204_05"
down_revision: str | Sequence[str] | None = "20261204_04"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

CAPTIONS = [
    ("Рогожка · вино и кофе", "180 BYN · диван 2,3 м"),
    ("Флок · моча кота", "230 BYN · диван 2,7 м + нейтрализация"),
    ("Велюр · следы собаки", "180 BYN · диван 2 м + удаление шерсти"),
    ("Велюр · запах квартирантов", "210 BYN · диван 2,7 м + антибактериальная"),
    ("Матрас · пылевые клещи", "110 BYN · 160×200, 1 сторона"),
    ("Шенилл · жир и кровь", "150 BYN · диван 2 м + сложное пятно"),
    ("Рогожка · детские краски и сок", "130 BYN · диван прямой 2 м"),
    ("Матрас · следы и отбеливание", "210 BYN · 180×200 (1 сторона) + отбеливание + запах"),
    ("Кресло + 4 стула · засаленность", "130 BYN · мягкое кресло + 4 стула"),
]


def upgrade() -> None:
    op.add_column(
        "site_images",
        sa.Column(
            "caption_title", sa.String(length=120), nullable=False, server_default=""
        ),
    )
    op.add_column(
        "site_images",
        sa.Column(
            "caption_text", sa.String(length=240), nullable=False, server_default=""
        ),
    )
    connection = op.get_bind()
    images = sa.table(
        "site_images",
        sa.column("key", sa.String()),
        sa.column("caption_title", sa.String()),
        sa.column("caption_text", sa.String()),
    )
    for index, (title, text) in enumerate(CAPTIONS, start=1):
        connection.execute(
            images.update()
            .where(images.c.key.in_([f"case_{index}_before", f"case_{index}_after"]))
            .values(caption_title=title, caption_text=text)
        )


def downgrade() -> None:
    op.drop_column("site_images", "caption_text")
    op.drop_column("site_images", "caption_title")
