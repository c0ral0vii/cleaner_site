"""Add idempotency key to orders.

Revision ID: 20261204_01
Revises: 20261203_02
Create Date: 2026-12-04
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20261204_01"
down_revision: str | Sequence[str] | None = "20261203_02"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "orders",
        sa.Column("idempotency_key", sa.String(length=64), nullable=True),
    )
    op.create_unique_constraint(
        "uq_orders_idempotency_key", "orders", ["idempotency_key"]
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_orders_idempotency_key", "orders", type_="unique"
    )
    op.drop_column("orders", "idempotency_key")
