from __future__ import annotations

from src.backend.dao import UnitOfWork
from src.config import settings
from src.services.media import delete_media_files

ORDER_STATUSES = {
    "accepted": ("🟡", "Новая"),
    "in_progress": ("🔵", "В работе"),
    "completed": ("🟢", "Выполнена"),
    "cancelled": ("⚫", "Отменена"),
}


async def change_order_status(
    *, order_id: int, status: str, admin_id: int
) -> bool:
    if status not in ORDER_STATUSES:
        raise ValueError("Неизвестный статус заявки")
    async with UnitOfWork() as unit_of_work:
        order = await unit_of_work.orders.get_for_update(order_id)
        if order is None:
            return False
        before = {"status": order.status}
        order.status = status
        unit_of_work.admin_audit_logs.create(
            admin_id=admin_id,
            action="order.status.update",
            entity_type="order",
            entity_id=str(order_id),
            before_data=before,
            after_data={"status": status},
        )
        await unit_of_work.commit()
        return True


async def delete_order(*, order_id: int, admin_id: int) -> bool:
    async with UnitOfWork() as unit_of_work:
        order = await unit_of_work.orders.get_with_attachments(order_id)
        if order is None:
            return False
        paths = [
            settings.media_dir / attachment.storage_path
            for attachment in order.attachments
        ]
        snapshot = {
            "phone": order.phone,
            "source": order.source,
            "status": order.status,
        }
        deleted = await unit_of_work.orders.delete(order_id)
        unit_of_work.admin_audit_logs.create(
            admin_id=admin_id,
            action="order.delete",
            entity_type="order",
            entity_id=str(order_id),
            before_data=snapshot,
            after_data=None,
        )
        await unit_of_work.commit()
    if deleted:
        await delete_media_files(paths)
    return deleted
