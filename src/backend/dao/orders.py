from __future__ import annotations

from typing import Any

from sqlalchemy import delete, func, select, update
from sqlalchemy.orm import selectinload

from src.backend.dao.base import BaseDAO
from src.db.models import Order


class OrderDAO(BaseDAO[Order]):
    model = Order

    async def create(self, values: dict[str, Any]) -> Order:
        order = self.add(Order(**values))
        await self._session.flush()
        return order

    async def get_by_idempotency_key(self, key: str) -> Order | None:
        return await self._session.scalar(
            select(Order).where(Order.idempotency_key == key)
        )

    async def list_recent(self, limit: int = 15) -> list[Order]:
        result = await self._session.scalars(
            select(Order).order_by(Order.id.desc()).limit(limit)
        )
        return list(result.all())

    async def list_page(
        self, *, offset: int, limit: int, status: str | None = None
    ) -> list[Order]:
        statement = select(Order)
        if status is not None:
            statement = statement.where(Order.status == status)
        result = await self._session.scalars(
            statement.order_by(Order.id.desc()).offset(offset).limit(limit)
        )
        return list(result.all())

    async def count(self, status: str | None = None) -> int:
        statement = select(func.count(Order.id))
        if status is not None:
            statement = statement.where(Order.status == status)
        return int(await self._session.scalar(statement) or 0)

    async def count_by_status(self) -> dict[str, int]:
        rows = await self._session.execute(
            select(Order.status, func.count(Order.id)).group_by(Order.status)
        )
        return {status: int(count) for status, count in rows.all()}

    async def get_with_attachments(self, order_id: int) -> Order | None:
        return await self._session.scalar(
            select(Order)
            .where(Order.id == order_id)
            .options(selectinload(Order.attachments))
        )

    async def get_for_update(self, order_id: int) -> Order | None:
        return await self._session.scalar(
            select(Order).where(Order.id == order_id).with_for_update()
        )

    async def set_status(self, order_id: int, status: str) -> bool:
        result = await self._session.execute(
            update(Order).where(Order.id == order_id).values(status=status)
        )
        return result.rowcount == 1

    async def delete(self, order_id: int) -> bool:
        result = await self._session.execute(
            delete(Order).where(Order.id == order_id)
        )
        return result.rowcount == 1

    async def list_notification_ids(
        self, statuses: tuple[str, ...], max_attempts: int, limit: int
    ) -> list[int]:
        result = await self._session.scalars(
            select(Order.id)
            .where(
                Order.notification_status.in_(statuses),
                Order.notification_attempts < max_attempts,
            )
            .order_by(Order.id)
            .limit(limit)
        )
        return list(result.all())

    async def reset_notification(self, order_id: int) -> None:
        await self._session.execute(
            update(Order)
            .where(Order.id == order_id)
            .values(
                notification_status="pending",
                notification_attempts=0,
                notification_error=None,
            )
        )

    async def claim_notification(
        self, order_id: int, statuses: tuple[str, ...], max_attempts: int
    ) -> bool:
        result = await self._session.execute(
            update(Order)
            .where(
                Order.id == order_id,
                Order.notification_status.in_(statuses),
                Order.notification_attempts < max_attempts,
            )
            .values(
                notification_status="processing",
                notification_attempts=Order.notification_attempts + 1,
                notification_error=None,
            )
        )
        return result.rowcount == 1

    async def set_notification_result(
        self, order_id: int, status: str, error: str | None
    ) -> None:
        await self._session.execute(
            update(Order)
            .where(Order.id == order_id)
            .values(notification_status=status, notification_error=error)
        )
