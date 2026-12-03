from __future__ import annotations

import hmac

from fastapi import APIRouter, BackgroundTasks, Header, HTTPException, status
from pydantic import BaseModel, Field

from src.config import settings

router = APIRouter(prefix="/internal", tags=["internal"])


class NotificationRequest(BaseModel):
    order_id: int = Field(gt=0)


def _authorize(authorization: str | None) -> None:
    expected = f"Bearer {settings.internal_service_token}"
    if (
        not settings.internal_service_token
        or not authorization
        or not hmac.compare_digest(authorization, expected)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized"
        )


@router.post("/telegram/notifications", status_code=status.HTTP_202_ACCEPTED)
async def enqueue_telegram_notification(
    request: NotificationRequest,
    background_tasks: BackgroundTasks,
    authorization: str | None = Header(default=None),
) -> dict[str, str]:
    _authorize(authorization)
    from src.bot.notifier import notify_order_to_admins

    background_tasks.add_task(notify_order_to_admins, request.order_id, force=True)
    return {"status": "queued"}
