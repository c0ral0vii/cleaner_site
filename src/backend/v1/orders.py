from __future__ import annotations

from pathlib import Path

from fastapi import (
    APIRouter,
    BackgroundTasks,
    File,
    Form,
    Header,
    HTTPException,
    UploadFile,
    status,
)
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

from src.backend.dao import UnitOfWork
from src.config import settings
from src.db.schemas import OrderCreated, OrderPayload
from src.services.media import (
    MediaValidationError,
    delete_media_files,
    save_order_upload,
)

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("", response_model=OrderCreated, status_code=status.HTTP_201_CREATED)
async def create_order(
    background_tasks: BackgroundTasks,
    payload: str = Form(...),
    files: list[UploadFile] = File(default_factory=list),
    idempotency_key: str | None = Header(
        default=None,
        alias="Idempotency-Key",
        min_length=16,
        max_length=64,
        pattern=r"^[A-Za-z0-9._:-]+$",
    ),
) -> OrderCreated:
    if len(files) > 10:
        raise HTTPException(
            status_code=413, detail="Можно прикрепить не более 10 файлов"
        )

    try:
        order_payload = OrderPayload.model_validate_json(payload)
    except ValidationError as exc:
        raise HTTPException(
            status_code=422, detail=exc.errors(include_url=False)
        ) from exc

    saved_paths: list[Path] = []
    try:
        async with UnitOfWork() as unit_of_work:
            if idempotency_key is not None:
                existing = await unit_of_work.orders.get_by_idempotency_key(
                    idempotency_key
                )
                if existing is not None:
                    return OrderCreated(
                        id=existing.id,
                        status=existing.status,
                        created_at=existing.created_at,
                    )

            order_values = order_payload.model_dump()
            order_values["idempotency_key"] = idempotency_key
            order = await unit_of_work.orders.create(order_values)
            for upload in files:
                storage_path, size, original_name = await save_order_upload(
                    upload, order.id
                )
                saved_paths.append(settings.media_dir / storage_path)
                unit_of_work.order_attachments.create(
                    order_id=order.id,
                    original_name=original_name,
                    content_type=(
                        upload.content_type or "application/octet-stream"
                    ).lower(),
                    storage_path=storage_path,
                    size=size,
                )
            await unit_of_work.commit()
            await unit_of_work.refresh(order)
    except MediaValidationError as exc:
        await delete_media_files(saved_paths)
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except IntegrityError:
        await delete_media_files(saved_paths)
        if idempotency_key is not None:
            async with UnitOfWork() as unit_of_work:
                existing = await unit_of_work.orders.get_by_idempotency_key(
                    idempotency_key
                )
                if existing is not None:
                    return OrderCreated(
                        id=existing.id,
                        status=existing.status,
                        created_at=existing.created_at,
                    )
        raise
    except Exception:
        await delete_media_files(saved_paths)
        raise

    from src.bot.notifier import notify_order_to_admins

    background_tasks.add_task(notify_order_to_admins, order.id)
    return OrderCreated(id=order.id, status=order.status, created_at=order.created_at)
