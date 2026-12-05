from __future__ import annotations

import asyncio
import html
import io
import logging
import re
from pathlib import Path

from aiogram import Bot
from aiogram.enums import ParseMode
from aiogram.types import (
    BufferedInputFile,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputMediaPhoto,
    InputMediaVideo,
)
from PIL import Image, ImageOps

from src.backend.dao import UnitOfWork
from src.config import settings
from src.db.models import Order
from src.services.media import get_existing_order_media

logger = logging.getLogger(__name__)
RETRYABLE_STATUSES = ("pending", "failed", "skipped")
TELEGRAM_PHOTO_MAX_SIDE = 4096
TELEGRAM_PHOTO_MAX_RATIO = 20


CHANNEL_LABELS = {
    "telegram": "Telegram",
    "viber": "Viber",
    "call": "Звонок",
}


def _escaped_text(value: str, max_length: int) -> str:
    if max_length <= 0:
        return ""
    escaped = html.escape(value)
    if len(escaped) <= max_length:
        return escaped
    result = escaped[: max(0, max_length - 1)]
    if result.rfind("&") > result.rfind(";"):
        result = result[: result.rfind("&")]
    return f"{result}…"


def _order_text(
    order: Order, *, max_length: int = 4096, footer: str | None = None
) -> str:
    title = f"🧾 <b>Новая заявка №{order.id}</b>"
    lines = [
        title,
        f"📞 <b>Телефон:</b> {html.escape(order.phone)}",
        f"💬 <b>Связь:</b> {CHANNEL_LABELS.get(order.reply_channel, html.escape(order.reply_channel))}",
    ]
    if order.name:
        lines.append(f"👤 <b>Имя:</b> {html.escape(order.name)}")
    if order.total is not None:
        lines.append(f"💰 <b>Сумма:</b> {order.total} {html.escape(order.currency)}")
    if order.comment:
        lines.append(
            f"📝 <b>Комментарий:</b> {_escaped_text(order.comment, 500)}"
        )

    base = "\n".join(lines)
    footer_block = f"\n\n{footer}" if footer else ""
    wrapper_length = len("\n\n<pre></pre>")
    summary_length = max(
        0, max_length - len(base) - len(footer_block) - wrapper_length
    )
    summary = _escaped_text(order.summary, summary_length)
    summary_block = f"\n\n<pre>{summary}</pre>" if summary else ""
    return f"{base}{summary_block}{footer_block}"


def _contact_urls(phone: str) -> dict[str, str]:
    digits = re.sub(r"\D", "", phone)
    base_url = settings.public_base_url.rstrip("/")
    return {
        "telegram": f"https://t.me/+{digits}",
        "viber": f"{base_url}/api/v1/contact-links/viber/{digits}",
        "call": f"{base_url}/api/v1/contact-links/call/{digits}",
    }


def contact_keyboard(
    phone: str,
    *,
    order_id: int | None = None,
    preferred_channel: str | None = None,
) -> InlineKeyboardMarkup:
    urls = _contact_urls(phone)

    def label(channel: str, text: str) -> str:
        return f"✓ {text}" if channel == preferred_channel else text

    rows = [
        [
            InlineKeyboardButton(
                text=label("telegram", "✈️ Telegram"),
                url=urls["telegram"],
            ),
            InlineKeyboardButton(
                text=label("viber", "💬 Viber"), url=urls["viber"]
            ),
        ],
        [
            InlineKeyboardButton(
                text=label("call", "📞 Позвонить"), url=urls["call"]
            )
        ],
    ]
    if order_id is not None:
        rows.append(
            [
                InlineKeyboardButton(
                    text="🔵 В работу",
                    callback_data=f"ost:{order_id}:in_progress:all:0",
                ),
                InlineKeyboardButton(
                    text="Открыть заявку",
                    callback_data=f"order:{order_id}:all:0",
                ),
            ]
        )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _prepare_telegram_photo_sync(path: Path) -> BufferedInputFile:
    """Create a Telegram-compatible copy without changing the stored original."""
    with Image.open(path) as source:
        image = ImageOps.exif_transpose(source)
        if getattr(image, "is_animated", False):
            image.seek(0)
        image = image.convert("RGB")
        image.thumbnail(
            (TELEGRAM_PHOTO_MAX_SIDE, TELEGRAM_PHOTO_MAX_SIDE),
            Image.Resampling.LANCZOS,
        )

        width, height = image.size
        if max(width, height) / max(1, min(width, height)) > TELEGRAM_PHOTO_MAX_RATIO:
            if width > height:
                target_height = max(
                    1,
                    (width + TELEGRAM_PHOTO_MAX_RATIO - 1)
                    // TELEGRAM_PHOTO_MAX_RATIO,
                )
                canvas = Image.new("RGB", (width, target_height), "white")
                canvas.paste(image, (0, (target_height - height) // 2))
            else:
                target_width = max(
                    1,
                    (height + TELEGRAM_PHOTO_MAX_RATIO - 1)
                    // TELEGRAM_PHOTO_MAX_RATIO,
                )
                canvas = Image.new("RGB", (target_width, height), "white")
                canvas.paste(image, ((target_width - width) // 2, 0))
            image = canvas

        output = io.BytesIO()
        image.save(output, "JPEG", quality=85, optimize=True)
    return BufferedInputFile(output.getvalue(), filename=f"{path.stem}.jpg")


async def prepare_telegram_photo(path: Path) -> BufferedInputFile:
    return await asyncio.to_thread(_prepare_telegram_photo_sync, path)


def _contact_links(phone: str) -> str:
    urls = _contact_urls(phone)
    return (
        f'<a href="{urls["telegram"]}">✈️ Telegram</a> · '
        f'<a href="{urls["viber"]}">💬 Viber</a> · '
        f'<a href="{urls["call"]}">📞 Позвонить</a>'
    )


async def notify_order_to_admins(order_id: int, *, force: bool = False) -> None:
    if force:
        async with UnitOfWork() as unit_of_work:
            await unit_of_work.orders.reset_notification(order_id)
            await unit_of_work.commit()

    async with UnitOfWork() as unit_of_work:
        claimed = await unit_of_work.orders.claim_notification(
            order_id, RETRYABLE_STATUSES, max_attempts=5
        )
        await unit_of_work.commit()
    if not claimed:
        return

    async with UnitOfWork() as unit_of_work:
        order = await unit_of_work.orders.get_with_attachments(order_id)
    if order is None:
        return
    if not settings.bot_token or not settings.admin_ids:
        async with UnitOfWork() as unit_of_work:
            await unit_of_work.orders.set_notification_result(
                order_id, "skipped", "BOT_TOKEN или ADMIN_IDS не настроены"
            )
            await unit_of_work.commit()
        return

    bot = Bot(settings.bot_token)
    errors: list[str] = []
    sent = 0
    try:
        for admin_id in settings.admin_ids:
            try:
                attachments = await get_existing_order_media(order.attachments)
                keyboard = contact_keyboard(
                    order.phone,
                    order_id=order.id,
                    preferred_channel=order.reply_channel,
                )
                if not attachments:
                    await bot.send_message(
                        admin_id,
                        _order_text(order),
                        parse_mode=ParseMode.HTML,
                        reply_markup=keyboard,
                    )
                elif len(attachments) == 1:
                    attachment, path = attachments[0]
                    caption = _order_text(order, max_length=1024)
                    if attachment.content_type.startswith("image/"):
                        await bot.send_photo(
                            admin_id,
                            await prepare_telegram_photo(path),
                            caption=caption,
                            parse_mode=ParseMode.HTML,
                            reply_markup=keyboard,
                        )
                    else:
                        await bot.send_video(
                            admin_id,
                            FSInputFile(path),
                            caption=caption,
                            parse_mode=ParseMode.HTML,
                            reply_markup=keyboard,
                        )
                else:
                    media = []
                    album_caption = _order_text(
                        order,
                        max_length=1024,
                        footer=_contact_links(order.phone),
                    )
                    for index, (attachment, path) in enumerate(attachments[:10]):
                        caption = album_caption if index == 0 else None
                        if attachment.content_type.startswith("image/"):
                            media.append(
                                InputMediaPhoto(
                                    media=await prepare_telegram_photo(path),
                                    caption=caption,
                                    parse_mode=ParseMode.HTML,
                                )
                            )
                        else:
                            media.append(
                                InputMediaVideo(
                                    media=FSInputFile(path),
                                    caption=caption,
                                    parse_mode=ParseMode.HTML,
                                )
                            )
                    await bot.send_media_group(admin_id, media)
                sent += 1
            except Exception as exc:  # Telegram errors must not break order creation.
                logger.exception(
                    "Failed to notify Telegram admin %s for order %s",
                    admin_id,
                    order_id,
                )
                errors.append(f"admin {admin_id}: {type(exc).__name__}")
    finally:
        await bot.session.close()

    async with UnitOfWork() as unit_of_work:
        await unit_of_work.orders.set_notification_result(
            order_id,
            "sent" if sent else "failed",
            "; ".join(errors)[:2000] or None,
        )
        await unit_of_work.commit()
