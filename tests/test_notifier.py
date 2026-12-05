from __future__ import annotations

import io

from PIL import Image

from src.bot.notifier import (
    _order_text,
    _prepare_telegram_photo_sync,
    contact_keyboard,
)
from src.db.models import Order


def test_photo_order_fits_single_telegram_caption() -> None:
    order = Order(
        id=42,
        source="photo_calculation",
        reply_channel="telegram",
        phone="+375 (29) 173-01-80",
        name="Игорь",
        comment="Комментарий " * 100,
        summary="Оценка по фотографиям " * 200,
        consent=True,
    )

    caption = _order_text(order, max_length=1024)

    assert len(caption) <= 1024
    assert "Новая заявка №42" in caption
    assert "Оценка по фотографиям" in caption


def test_contact_keyboard_uses_customer_phone() -> None:
    keyboard = contact_keyboard("+375 (29) 173-01-80")
    buttons = [button for row in keyboard.inline_keyboard for button in row]

    assert buttons[0].url == "https://t.me/+375291730180"
    assert buttons[1].url.endswith(
        "/api/v1/contact-links/viber/375291730180"
    )
    assert buttons[2].url.endswith(
        "/api/v1/contact-links/call/375291730180"
    )


def test_contact_keyboard_marks_preferred_channel() -> None:
    keyboard = contact_keyboard(
        "+375 (29) 173-01-80", preferred_channel="viber"
    )
    buttons = [button for row in keyboard.inline_keyboard for button in row]

    assert buttons[1].text.startswith("✓")
    assert not buttons[0].text.startswith("✓")


def test_prepare_telegram_photo_limits_large_dimensions(tmp_path) -> None:
    source = tmp_path / "large.jpg"
    Image.new("RGB", (7000, 4000), "white").save(source, "JPEG")

    prepared = _prepare_telegram_photo_sync(source)

    with Image.open(io.BytesIO(prepared.data)) as image:
        assert max(image.size) <= 4096
        assert sum(image.size) <= 10_000
