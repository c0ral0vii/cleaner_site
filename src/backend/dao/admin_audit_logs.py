from __future__ import annotations

from typing import Any

from sqlalchemy import func, select

from src.backend.dao.base import BaseDAO
from src.db.models import AdminAuditLog


class AdminAuditLogDAO(BaseDAO[AdminAuditLog]):
    model = AdminAuditLog

    def create(
        self,
        *,
        admin_id: int,
        action: str,
        entity_type: str,
        entity_id: str,
        before_data: dict[str, Any] | None,
        after_data: dict[str, Any] | None,
    ) -> AdminAuditLog:
        return self.add(
            AdminAuditLog(
                admin_id=admin_id,
                action=action,
                entity_type=entity_type,
                entity_id=entity_id,
                before_data=before_data,
                after_data=after_data,
            )
        )

    async def list_page(
        self,
        *,
        offset: int,
        limit: int,
        entity_types: tuple[str, ...] | None = None,
    ) -> list[AdminAuditLog]:
        statement = select(AdminAuditLog)
        if entity_types is not None:
            statement = statement.where(
                AdminAuditLog.entity_type.in_(entity_types)
            )
        result = await self._session.scalars(
            statement.order_by(AdminAuditLog.id.desc()).offset(offset).limit(limit)
        )
        return list(result.all())

    async def count(self, entity_types: tuple[str, ...] | None = None) -> int:
        statement = select(func.count(AdminAuditLog.id))
        if entity_types is not None:
            statement = statement.where(
                AdminAuditLog.entity_type.in_(entity_types)
            )
        return int(
            await self._session.scalar(statement) or 0
        )
