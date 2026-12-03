from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.backend.dao.admin_audit_logs import AdminAuditLogDAO
from src.backend.dao.calculator_settings import CalculatorSettingsDAO
from src.backend.dao.order_attachments import OrderAttachmentDAO
from src.backend.dao.orders import OrderDAO
from src.backend.dao.site_contacts import SiteContactsDAO
from src.backend.dao.site_images import SiteImageDAO
from src.db.engine import async_session


class UnitOfWork:
    def __init__(
        self, session_factory: async_sessionmaker[AsyncSession] = async_session
    ) -> None:
        self._session_factory = session_factory

    async def __aenter__(self) -> UnitOfWork:
        self._session = self._session_factory()
        self.orders = OrderDAO(self._session)
        self.order_attachments = OrderAttachmentDAO(self._session)
        self.calculator_settings = CalculatorSettingsDAO(self._session)
        self.site_contacts = SiteContactsDAO(self._session)
        self.site_images = SiteImageDAO(self._session)
        self.admin_audit_logs = AdminAuditLogDAO(self._session)
        return self

    async def __aexit__(self, exc_type, exc_value, traceback) -> None:
        if exc_type is not None:
            await self._session.rollback()
        await self._session.close()

    async def commit(self) -> None:
        await self._session.commit()

    async def rollback(self) -> None:
        await self._session.rollback()

    async def refresh(self, instance: object) -> None:
        await self._session.refresh(instance)
