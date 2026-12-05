from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

from src.backend.dao import (
    AdminAuditLogDAO,
    CalculatorSettingsDAO,
    OrderAttachmentDAO,
    OrderDAO,
    SiteContactsDAO,
    SiteImageDAO,
    UnitOfWork,
)
from src.db.models import Order


async def test_unit_of_work_exposes_dao_for_every_model() -> None:
    session = MagicMock()
    session.flush = AsyncMock()
    session.commit = AsyncMock()
    session.rollback = AsyncMock()
    session.close = AsyncMock()
    session_factory = MagicMock(return_value=session)

    async with UnitOfWork(session_factory) as unit_of_work:
        assert isinstance(unit_of_work.orders, OrderDAO)
        assert isinstance(unit_of_work.order_attachments, OrderAttachmentDAO)
        assert isinstance(
            unit_of_work.calculator_settings, CalculatorSettingsDAO
        )
        assert isinstance(unit_of_work.site_contacts, SiteContactsDAO)
        assert isinstance(unit_of_work.site_images, SiteImageDAO)
        assert isinstance(unit_of_work.admin_audit_logs, AdminAuditLogDAO)

        order = await unit_of_work.orders.create(
            {
                "source": "calculator",
                "reply_channel": "call",
                "phone": "+375291234567",
                "summary": "Тестовая заявка",
                "consent": True,
            }
        )
        unit_of_work.order_attachments.create(
            order_id=order.id,
            original_name="photo.jpg",
            content_type="image/jpeg",
            storage_path="orders/1/photo.jpg",
            size=100,
        )
        unit_of_work.admin_audit_logs.create(
            admin_id=1,
            action="test.create",
            entity_type="test",
            entity_id="1",
            before_data=None,
            after_data={"created": True},
        )
        await unit_of_work.commit()

    assert order.phone == "+375291234567"
    assert session.add.call_count == 3
    session.flush.assert_awaited_once()
    session.commit.assert_awaited_once()
    session.close.assert_awaited_once()


async def test_order_dao_finds_order_by_idempotency_key() -> None:
    order = Order(
        id=42,
        idempotency_key="request-1234567890",
        source="calculator",
        reply_channel="call",
        phone="+375291234567",
        summary="Тестовая заявка",
        consent=True,
    )
    session = MagicMock()
    session.scalar = AsyncMock(return_value=order)

    result = await OrderDAO(session).get_by_idempotency_key(
        "request-1234567890"
    )

    assert result is order
    session.scalar.assert_awaited_once()
