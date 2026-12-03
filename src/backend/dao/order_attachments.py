from __future__ import annotations

from src.backend.dao.base import BaseDAO
from src.db.models import OrderAttachment


class OrderAttachmentDAO(BaseDAO[OrderAttachment]):
    model = OrderAttachment

    def create(
        self,
        *,
        order_id: int,
        original_name: str,
        content_type: str,
        storage_path: str,
        size: int,
    ) -> OrderAttachment:
        return self.add(
            OrderAttachment(
                order_id=order_id,
                original_name=original_name,
                content_type=content_type,
                storage_path=storage_path,
                size=size,
            )
        )
