from __future__ import annotations

from datetime import UTC, datetime

from src.bot.routers.admin_handler import (
    _audit_keyboard,
    _items_keyboard,
    _calculator_item_value,
    _order_keyboard,
    _orders_keyboard,
    main_keyboard,
)
from src.db.models import Order


def _callback_data(markup) -> list[str]:
    return [
        button.callback_data
        for row in markup.inline_keyboard
        for button in row
        if button.callback_data is not None
    ]


def test_admin_keyboards_keep_callback_data_within_telegram_limit() -> None:
    order = Order(
        id=42,
        source="calculator",
        reply_channel="telegram",
        phone="+375291730180",
        summary="Заявка",
        consent=True,
        status="accepted",
        created_at=datetime.now(UTC),
    )
    item = {
        "code": "item|mattress_sizes|1234567890",
        "name": "Большой матрас",
        "value": 100,
        "unit": "BYN",
        "can_rename": True,
    }
    markups = [
        main_keyboard({"accepted": 1}),
        _orders_keyboard(
            [order], current_filter="accepted", page=1, pages=3
        ),
        _order_keyboard(order, current_filter="accepted", page=1),
        _items_keyboard("mattress", [item], 0),
        _items_keyboard("extras~mattress", [item], 0),
        _audit_keyboard("orders", 1, 3),
    ]

    callbacks = [data for markup in markups for data in _callback_data(markup)]
    assert callbacks
    assert all(len(data.encode()) <= 64 for data in callbacks)


def test_orders_keyboard_has_stable_pagination() -> None:
    markup = _orders_keyboard([], current_filter="all", page=1, pages=3)
    pagination = markup.inline_keyboard[-2]

    assert [button.text for button in pagination] == ["‹", "2/3", "›"]
    assert pagination[0].callback_data == "orders:all:0"
    assert pagination[2].callback_data == "orders:all:2"


def test_calculator_keyboard_hides_unavailable_page_buttons() -> None:
    item = {
        "code": "service|pet_hair",
        "name": "Удаление шерсти",
        "value": 20,
        "unit": "BYN",
        "prefix": "от",
        "can_rename": True,
    }

    single_page = _items_keyboard("extras", [item], 0)
    assert not any(
        "Стр." in button.text
        for row in single_page.inline_keyboard
        for button in row
    )

    two_pages = _items_keyboard("extras", [item] * 7, 1)
    pagination = two_pages.inline_keyboard[-2]
    assert [button.text for button in pagination] == ["‹ Назад", "Стр. 2 из 2"]
    assert all(button.callback_data != "noop" for button in pagination[:1])


def test_calculator_values_have_clear_units() -> None:
    assert _calculator_item_value({"value": 1.2, "unit": "коэф."}) == "×1,2"
    assert _calculator_item_value(
        {"value": 20, "unit": "BYN", "prefix": "от"}
    ) == "от 20 BYN"


def test_audit_keyboard_preserves_filter_during_pagination() -> None:
    markup = _audit_keyboard("media", 1, 4)
    pagination = markup.inline_keyboard[-2]

    assert [button.text for button in pagination] == ["‹", "2/4", "›"]
    assert pagination[0].callback_data == "audit:media:0"
    assert pagination[2].callback_data == "audit:media:2"
