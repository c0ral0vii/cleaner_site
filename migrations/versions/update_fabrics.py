"""Limit calculator fabric options.

Revision ID: 20261203_02
Revises: 20261203_01
Create Date: 2026-12-03
"""

from collections.abc import Sequence
from typing import Any

import sqlalchemy as sa
from alembic import op

revision: str = "20261203_02"
down_revision: str | Sequence[str] | None = "20261203_01"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

FABRICS: list[dict[str, Any]] = [
    {"id": "unknown", "name": "Не знаю — уточним по фото", "coef": 1},
    {"id": "std", "name": "Стандартная (гладкая, без ворса)", "coef": 1},
    {"id": "flock", "name": "Флок (короткий ворс)", "coef": 2},
    {
        "id": "suede",
        "name": "Искусственная замша (матовая, гладкая)",
        "coef": 1.5,
    },
]

PREVIOUS_FABRICS: list[dict[str, Any]] = [
    {"id": "std", "name": "Стандарт (рогожка, шенилл)", "coef": 1},
    {"id": "velour", "name": "Велюр", "coef": 1},
    {"id": "suede", "name": "Искусственная замша", "coef": 1.5},
    {"id": "flock", "name": "Флок / шерсть / хлопок", "coef": 2},
    {"id": "unknown", "name": "Не знаю / уточним по фото", "coef": 1},
]


def _replace_fabrics(fabrics: list[dict[str, Any]]) -> None:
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
        config["fabrics"] = fabrics
        connection.execute(
            settings.update()
            .where(settings.c.id == row.id)
            .values(config=config, version=row.version + 1)
        )


def upgrade() -> None:
    _replace_fabrics(FABRICS)


def downgrade() -> None:
    _replace_fabrics(PREVIOUS_FABRICS)
