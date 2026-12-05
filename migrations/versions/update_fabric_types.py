"""Update fabric types shown in the calculator.

Revision ID: 20261204_04
Revises: 20261204_03
Create Date: 2026-12-04
"""

from collections.abc import Sequence
from typing import Any

import sqlalchemy as sa
from alembic import op

revision: str = "20261204_04"
down_revision: str | Sequence[str] | None = "20261204_03"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

FABRICS: list[dict[str, Any]] = [
    {"id": "unknown", "name": "Не знаю — по фото", "coef": 1},
    {"id": "std", "name": "Гладкая ткань (без ворса)", "coef": 1},
    {"id": "velour", "name": "Короткий ворс (велюр)", "coef": 1},
    {"id": "flock", "name": "Флок", "coef": 2},
    {"id": "suede", "name": "Искусственная замша", "coef": 1.5},
]

PREVIOUS_FABRICS: list[dict[str, Any]] = [
    {"id": "unknown", "name": "Не знаю — уточним по фото", "coef": 1},
    {"id": "std", "name": "Стандартная (гладкая, без ворса)", "coef": 1},
    {"id": "flock", "name": "Флок (короткий ворс)", "coef": 2},
    {
        "id": "suede",
        "name": "Искусственная замша (матовая, гладкая)",
        "coef": 1.5,
    },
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
