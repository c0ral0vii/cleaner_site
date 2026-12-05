"""Add editable quick calculation sets.

Revision ID: 20261204_06
Revises: 20261204_05
Create Date: 2026-12-04
"""

from collections.abc import Sequence
from typing import Any

import sqlalchemy as sa
from alembic import op

revision: str = "20261204_06"
down_revision: str | Sequence[str] | None = "20261204_05"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

QUICK_SETS: list[dict[str, Any]] = [
    {
        "id": "cat_sofa",
        "name": "Кот пометил диван",
        "subtitle": "Прямой 2 м + запах",
        "icon": "🐱",
        "price": 160,
    },
    {
        "id": "mattress",
        "name": "Матрас 160×200",
        "subtitle": "1 сторона + сушка",
        "icon": "🛏️",
        "price": 110,
    },
    {
        "id": "corner_pillows",
        "name": "Угловой + 2 подушки",
        "subtitle": "Диван 2,7 м",
        "icon": "🛋️",
        "price": 200,
    },
    {
        "id": "chair_stools",
        "name": "Кресло + 4 стула",
        "subtitle": "Со спинкой",
        "icon": "🪑",
        "price": 130,
    },
    {
        "id": "wine_sofa",
        "name": "Вино или кофе",
        "subtitle": "Диван до 2,3 м, велюр",
        "icon": "☕",
        "price": 150,
    },
    {
        "id": "bu_sofa",
        "name": "Б/у угловой диван",
        "subtitle": "2,7 м + запах + санитария",
        "icon": "📦",
        "price": 190,
    },
]


def _update_config(*, remove: bool) -> None:
    connection = op.get_bind()
    settings = sa.table(
        "calculator_settings",
        sa.column("id", sa.Integer()),
        sa.column("config", sa.JSON()),
        sa.column("version", sa.Integer()),
    )
    rows = connection.execute(
        sa.select(settings.c.id, settings.c.config, settings.c.version)
    )
    for row in rows:
        config = dict(row.config)
        if remove:
            config.pop("quick_sets", None)
        else:
            config["quick_sets"] = QUICK_SETS
        connection.execute(
            settings.update()
            .where(settings.c.id == row.id)
            .values(config=config, version=row.version + 1)
        )


def upgrade() -> None:
    _update_config(remove=False)


def downgrade() -> None:
    _update_config(remove=True)
