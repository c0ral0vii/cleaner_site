from __future__ import annotations

import html
import io
import math
from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

from aiogram import Bot, F, Router
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramAPIError, TelegramBadRequest
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, FSInputFile, InlineKeyboardButton, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from src.backend.dao import UnitOfWork
from src.bot.notifier import contact_keyboard
from src.db.models import Order, SiteImage
from src.services.calculator import (
    GROUPS,
    SIMPLE_GROUPS,
    calculator_group_for_code,
    create_calculator_item,
    delete_calculator_item,
    get_calculator_group_items,
    get_calculator_item,
    get_calculator_settings,
    save_calculator_item,
)
from src.services.contacts import (
    CONTACT_FIELDS,
    contacts_to_dict,
    get_site_contacts,
    save_site_contact,
)
from src.services.media import (
    MediaValidationError,
    delete_media_files,
    get_site_image,
    get_site_images,
    replace_site_image,
    resolve_local_media,
)
from src.services.orders import ORDER_STATUSES, change_order_status, delete_order

router = Router(name="admin")
PAGE_SIZE = 6
LOCAL_TIMEZONE = ZoneInfo("Europe/Minsk")
ORDER_FILTERS = {
    "all": "Все",
    "accepted": "Новые",
    "in_progress": "В работе",
    "completed": "Выполнены",
    "cancelled": "Отменены",
}


class AdminState(StatesGroup):
    waiting_calculator_value = State()
    waiting_calculator_name = State()
    waiting_image = State()
    waiting_contact_value = State()
    waiting_calculator_create_name = State()
    waiting_calculator_create_value = State()


async def _safe_edit_text(message: Message, text: str, **kwargs: Any) -> None:
    try:
        await message.edit_text(text, **kwargs)
    except TelegramBadRequest as exc:
        if "message is not modified" not in str(exc).lower():
            raise


async def _remember_input_prompt(
    callback: CallbackQuery, state: FSMContext, prompt: Message
) -> None:
    await state.update_data(
        origin_chat_id=callback.message.chat.id,
        origin_message_id=callback.message.message_id,
        prompt_message_id=prompt.message_id,
    )


async def _finish_text_input(
    message: Message,
    state: FSMContext,
    bot: Bot,
    *,
    text: str,
    reply_markup: Any,
) -> None:
    data = await state.get_data()
    await state.clear()
    edited = False
    try:
        await bot.edit_message_text(
            chat_id=data["origin_chat_id"],
            message_id=data["origin_message_id"],
            text=text,
            reply_markup=reply_markup,
            parse_mode=ParseMode.HTML,
        )
        edited = True
    except (KeyError, TelegramBadRequest):
        pass
    for message_id in (data.get("prompt_message_id"), message.message_id):
        if message_id is None:
            continue
        try:
            await bot.delete_message(message.chat.id, message_id)
        except TelegramBadRequest:
            pass
    if not edited:
        await message.answer(
            text, reply_markup=reply_markup, parse_mode=ParseMode.HTML
        )


def main_keyboard(counts: dict[str, int] | None = None) -> Any:
    counts = counts or {}
    builder = InlineKeyboardBuilder()
    attention = counts.get("accepted", 0) + counts.get("in_progress", 0)
    builder.button(
        text=f"📥 Заявки · {attention}", callback_data="orders:all:0"
    )
    builder.button(text="🧮 Цены", callback_data="menu:calculator")
    builder.button(text="🖼 Медиа", callback_data="menu:images")
    builder.button(text="☎️ Контакты", callback_data="menu:contacts")
    builder.button(text="🕘 История", callback_data="audit:all:0")
    builder.button(text="↻ Обновить", callback_data="menu:main")
    builder.adjust(1, 2, 2, 1)
    return builder.as_markup()


def back_keyboard(target: str = "menu:main") -> Any:
    return InlineKeyboardBuilder(
        [[InlineKeyboardButton(text="← Назад", callback_data=target)]]
    ).as_markup()


async def show_main(message: Message, *, edit: bool = False) -> None:
    async with UnitOfWork() as unit_of_work:
        counts = await unit_of_work.orders.count_by_status()
        total = await unit_of_work.orders.count()
    text = (
        "<b>Химчистка · управление</b>\n"
        "Сайт, заявки и контент в одном месте.\n\n"
        f"🟡 Новые: <b>{counts.get('accepted', 0)}</b>\n"
        f"🔵 В работе: <b>{counts.get('in_progress', 0)}</b>\n"
        f"Всего заявок: {total}"
    )
    if edit:
        await _safe_edit_text(
            message,
            text, reply_markup=main_keyboard(counts), parse_mode=ParseMode.HTML
        )
    else:
        await message.answer(
            text, reply_markup=main_keyboard(counts), parse_mode=ParseMode.HTML
        )


@router.message(CommandStart())
async def start(message: Message, state: FSMContext) -> None:
    await state.clear()
    await show_main(message)


@router.message(Command("menu"))
async def menu(message: Message, state: FSMContext) -> None:
    await state.clear()
    await show_main(message)


@router.message(Command("help"))
async def help_command(message: Message) -> None:
    await message.answer(
        "<b>Как работать с ботом</b>\n\n"
        "• Заявки — обработка клиентов и статусы\n"
        "• Цены — калькулятор на сайте\n"
        "• Медиа — изображения сайта\n"
        "• Контакты — телефон и соцсети\n"
        "• История — журнал действий администраторов\n\n"
        "Ввод можно отменить командой /cancel.",
        parse_mode=ParseMode.HTML,
    )


@router.message(Command("settings"))
async def settings_command(message: Message, state: FSMContext) -> None:
    await state.clear()
    builder = InlineKeyboardBuilder()
    builder.button(text="🧮 Цены", callback_data="menu:calculator")
    builder.button(text="🖼 Медиа", callback_data="menu:images")
    builder.button(text="☎️ Контакты", callback_data="menu:contacts")
    builder.button(text="← Главная", callback_data="menu:main")
    builder.adjust(2, 1, 1)
    await message.answer(
        "<b>Настройки сайта</b>\nВыберите раздел, который нужно изменить.",
        reply_markup=builder.as_markup(),
        parse_mode=ParseMode.HTML,
    )


@router.message(Command("cancel"))
async def cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Действие отменено. Откройте /menu.")


@router.callback_query(F.data == "menu:main")
async def main_menu(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.answer()
    await show_main(callback.message, edit=True)


def contacts_keyboard() -> Any:
    builder = InlineKeyboardBuilder()
    builder.button(text="📞 Изменить телефон", callback_data="contact:phone")
    builder.button(
        text="✈️ Изменить Telegram",
        callback_data="contact:telegram_username",
    )
    builder.button(
        text="📷 Изменить Instagram",
        callback_data="contact:instagram_url",
    )
    builder.button(text="← Меню", callback_data="menu:main")
    builder.adjust(1)
    return builder.as_markup()


def _contacts_text(values: dict[str, Any], *, saved: str | None = None) -> str:
    prefix = f"✅ {html.escape(saved)} обновлён\n\n" if saved else ""
    return (
        f"{prefix}<b>Контакты сайта</b>\n\n"
        f"Телефон: <code>{html.escape(values['phone_display'])}</code>\n"
        f"Telegram: <code>@{html.escape(values['telegram_username'])}</code>\n"
        f"Instagram: <code>@{html.escape(values['instagram_username'])}</code>"
    )


@router.callback_query(F.data == "menu:contacts")
async def contacts_menu(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    contacts = await get_site_contacts()
    if contacts is None:
        await callback.answer("Контакты не инициализированы", show_alert=True)
        return
    values = contacts_to_dict(contacts)
    await callback.answer()
    await callback.message.edit_text(
        _contacts_text(values),
        reply_markup=contacts_keyboard(),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data.startswith("contact:"))
async def request_contact_change(
    callback: CallbackQuery, state: FSMContext
) -> None:
    field = callback.data.split(":", 1)[1]
    if field not in CONTACT_FIELDS:
        await callback.answer("Неизвестное поле", show_alert=True)
        return
    await state.set_state(AdminState.waiting_contact_value)
    await state.update_data(contact_field=field)
    await callback.answer()
    prompt = await callback.message.answer(
        f"Отправьте новое значение для «{CONTACT_FIELDS[field]}».\n"
        "Для отмены: /cancel"
    )
    await _remember_input_prompt(callback, state, prompt)


@router.message(AdminState.waiting_contact_value)
async def save_contact_change(
    message: Message, state: FSMContext, bot: Bot
) -> None:
    data = await state.get_data()
    field = data.get("contact_field")
    if field not in CONTACT_FIELDS or not message.text:
        await message.answer(
            "Не удалось прочитать значение. Попробуйте ещё раз или отправьте /cancel."
        )
        return
    try:
        contacts = await save_site_contact(
            admin_id=message.from_user.id,
            field=field,
            raw_value=message.text,
        )
    except LookupError:
        await state.clear()
        await message.answer("Контакты сайта не инициализированы.")
        return
    except (KeyError, ValueError) as exc:
        await message.answer(
            f"Ошибка: {html.escape(str(exc))}\n"
            "Попробуйте ещё раз или отправьте /cancel."
        )
        return

    values = contacts_to_dict(contacts)
    await _finish_text_input(
        message,
        state,
        bot,
        text=_contacts_text(values, saved=CONTACT_FIELDS[field]),
        reply_markup=contacts_keyboard(),
    )


def _status_badge(status: str) -> str:
    icon, title = ORDER_STATUSES.get(status, ("⚪", status))
    return f"{icon} {title}"


def _order_time(value: datetime) -> str:
    if value.tzinfo is not None:
        value = value.astimezone(LOCAL_TIMEZONE)
    return value.strftime("%d.%m · %H:%M")


def _orders_keyboard(
    orders: list[Order], *, current_filter: str, page: int, pages: int
) -> Any:
    builder = InlineKeyboardBuilder()
    filter_buttons = []
    for code, title in ORDER_FILTERS.items():
        marker = "● " if code == current_filter else ""
        filter_buttons.append(
            InlineKeyboardButton(
                text=f"{marker}{title}", callback_data=f"orders:{code}:0"
            )
        )
    builder.row(*filter_buttons[:3])
    builder.row(*filter_buttons[3:])
    for order in orders:
        builder.row(
            InlineKeyboardButton(
                text=(
                    f"{_status_badge(order.status).split()[0]} №{order.id} · "
                    f"{_order_time(order.created_at)} · {order.phone}"
                ),
                callback_data=f"order:{order.id}:{current_filter}:{page}",
            )
        )
    builder.row(
        InlineKeyboardButton(
            text="‹",
            callback_data=(
                f"orders:{current_filter}:{page - 1}" if page > 0 else "noop"
            ),
        ),
        InlineKeyboardButton(text=f"{page + 1}/{pages}", callback_data="noop"),
        InlineKeyboardButton(
            text="›",
            callback_data=(
                f"orders:{current_filter}:{page + 1}"
                if page + 1 < pages
                else "noop"
            ),
        ),
    )
    builder.row(
        InlineKeyboardButton(text="← Главная", callback_data="menu:main"),
        InlineKeyboardButton(
            text="↻ Обновить",
            callback_data=f"orders:{current_filter}:{page}",
        ),
    )
    return builder.as_markup()


async def _show_orders(
    callback: CallbackQuery, *, current_filter: str, page: int
) -> None:
    status = None if current_filter == "all" else current_filter
    async with UnitOfWork() as unit_of_work:
        total = await unit_of_work.orders.count(status)
        pages = max(1, math.ceil(total / PAGE_SIZE))
        page = max(0, min(page, pages - 1))
        orders = await unit_of_work.orders.list_page(
            offset=page * PAGE_SIZE,
            limit=PAGE_SIZE,
            status=status,
        )
    title = ORDER_FILTERS.get(current_filter, "Все")
    empty_text = "\n\nВ этом разделе пока нет заявок." if not orders else ""
    await _safe_edit_text(
        callback.message,
        f"<b>Заявки · {html.escape(title)}</b>\n"
        f"Найдено: {total}{empty_text}",
        reply_markup=_orders_keyboard(
            orders,
            current_filter=current_filter,
            page=page,
            pages=pages,
        ),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data == "menu:orders")
async def legacy_orders_menu(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.answer()
    await _show_orders(callback, current_filter="all", page=0)


@router.callback_query(F.data.startswith("orders:"))
async def orders_menu(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    _, current_filter, raw_page = callback.data.split(":", 2)
    if current_filter not in ORDER_FILTERS:
        await callback.answer("Фильтр не найден", show_alert=True)
        return
    await callback.answer()
    await _show_orders(
        callback, current_filter=current_filter, page=int(raw_page)
    )


def _order_keyboard(
    order: Order, *, current_filter: str, page: int
) -> Any:
    builder = InlineKeyboardBuilder(
        markup=contact_keyboard(order.phone).inline_keyboard
    )
    status_buttons = []
    for status, (icon, title) in ORDER_STATUSES.items():
        label = f"✓ {title}" if status == order.status else f"{icon} {title}"
        status_buttons.append(
            InlineKeyboardButton(
                text=label,
                callback_data=f"ost:{order.id}:{status}:{current_filter}:{page}",
            )
        )
    builder.row(*status_buttons[:2])
    builder.row(*status_buttons[2:])
    builder.row(
        InlineKeyboardButton(
            text="🗑 Удалить",
            callback_data=f"odel:{order.id}:{current_filter}:{page}",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="← К заявкам",
            callback_data=f"orders:{current_filter}:{page}",
        )
    )
    return builder.as_markup()


async def _show_order(
    callback: CallbackQuery,
    *,
    order_id: int,
    current_filter: str,
    page: int,
) -> None:
    async with UnitOfWork() as unit_of_work:
        order = await unit_of_work.orders.get_with_attachments(order_id)
    if order is None:
        await callback.message.edit_text(
            "Заявка не найдена.",
            reply_markup=back_keyboard(f"orders:{current_filter}:{page}"),
        )
        return

    text = [
        f"<b>Заявка №{order.id}</b> · {_status_badge(order.status)}",
        f"<i>{_order_time(order.created_at)}</i>",
        "",
        f"📞 <code>{html.escape(order.phone)}</code>",
        f"Канал: {html.escape(order.reply_channel)}",
        f"Источник: {html.escape(order.source)}",
        f"Вложений: {len(order.attachments)}",
    ]
    if order.name:
        text.append(f"Клиент: {html.escape(order.name)}")
    if order.total is not None:
        text.append(f"Сумма: <b>{order.total} {html.escape(order.currency)}</b>")
    if order.comment:
        text.append(f"\nКомментарий: {html.escape(order.comment)}")
    text.extend(("", f"<blockquote>{html.escape(order.summary[:1800])}</blockquote>"))
    kwargs = {
        "reply_markup": _order_keyboard(
            order, current_filter=current_filter, page=page
        ),
        "parse_mode": ParseMode.HTML,
    }
    if callback.message.text is not None:
        await callback.message.edit_text("\n".join(text), **kwargs)
    else:
        await callback.message.answer("\n".join(text), **kwargs)


@router.callback_query(F.data.startswith("order:"))
async def order_details(callback: CallbackQuery) -> None:
    parts = callback.data.split(":")
    await callback.answer()
    await _show_order(
        callback,
        order_id=int(parts[1]),
        current_filter=parts[2] if len(parts) > 2 else "all",
        page=int(parts[3]) if len(parts) > 3 else 0,
    )


@router.callback_query(F.data.startswith("ost:"))
async def update_order_status(callback: CallbackQuery) -> None:
    _, raw_id, status, current_filter, raw_page = callback.data.split(":", 4)
    updated = await change_order_status(
        order_id=int(raw_id),
        status=status,
        admin_id=callback.from_user.id,
    )
    await callback.answer(
        "Статус обновлён" if updated else "Заявка не найдена",
        show_alert=not updated,
    )
    if updated:
        await _show_order(
            callback,
            order_id=int(raw_id),
            current_filter=current_filter,
            page=int(raw_page),
        )


@router.callback_query(F.data.startswith("odel:"))
async def confirm_order_delete(callback: CallbackQuery) -> None:
    _, raw_id, current_filter, raw_page = callback.data.split(":", 3)
    await callback.answer()
    builder = InlineKeyboardBuilder()
    builder.button(
        text="Удалить безвозвратно",
        callback_data=f"odelok:{raw_id}:{current_filter}:{raw_page}",
    )
    builder.button(
        text="Отмена",
        callback_data=f"order:{raw_id}:{current_filter}:{raw_page}",
    )
    builder.adjust(1)
    await callback.message.edit_text(
        f"<b>Удалить заявку №{raw_id}?</b>\n\n"
        "Заявка и прикреплённые файлы будут удалены. "
        "Это действие нельзя отменить.",
        reply_markup=builder.as_markup(),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data.startswith("odelok:"))
async def execute_order_delete(callback: CallbackQuery) -> None:
    _, raw_id, current_filter, raw_page = callback.data.split(":", 3)
    deleted = await delete_order(
        order_id=int(raw_id), admin_id=callback.from_user.id
    )
    await callback.answer(
        "Заявка удалена" if deleted else "Заявка уже удалена",
        show_alert=not deleted,
    )
    await _show_orders(
        callback, current_filter=current_filter, page=int(raw_page)
    )


@router.callback_query(F.data == "noop")
async def noop(callback: CallbackQuery) -> None:
    await callback.answer()


AUDIT_ACTIONS = {
    "order.status.update": "Статус заявки",
    "order.delete": "Удаление заявки",
    "calculator.value.update": "Цена",
    "calculator.name.update": "Название",
    "calculator.item.create": "Новая позиция",
    "calculator.item.delete": "Удаление позиции",
    "site_image.update": "Изображение",
    "site_contacts.phone.update": "Телефон сайта",
    "site_contacts.telegram_username.update": "Telegram сайта",
    "site_contacts.instagram_url.update": "Instagram сайта",
}
AUDIT_FILTERS: dict[str, tuple[str, tuple[str, ...] | None]] = {
    "all": ("Все", None),
    "orders": ("Заявки", ("order",)),
    "calculator": ("Цены", ("calculator_item",)),
    "media": ("Медиа", ("site_image",)),
    "contacts": ("Контакты", ("site_contacts",)),
}


def _audit_keyboard(
    current_filter: str, page: int, pages: int
) -> Any:
    builder = InlineKeyboardBuilder()
    filter_buttons = []
    for code, (title, _) in AUDIT_FILTERS.items():
        marker = "● " if code == current_filter else ""
        filter_buttons.append(
            InlineKeyboardButton(
                text=f"{marker}{title}", callback_data=f"audit:{code}:0"
            )
        )
    builder.row(*filter_buttons[:3])
    builder.row(*filter_buttons[3:])
    builder.row(
        InlineKeyboardButton(
            text="‹",
            callback_data=(
                f"audit:{current_filter}:{page - 1}" if page > 0 else "noop"
            ),
        ),
        InlineKeyboardButton(text=f"{page + 1}/{pages}", callback_data="noop"),
        InlineKeyboardButton(
            text="›",
            callback_data=(
                f"audit:{current_filter}:{page + 1}"
                if page + 1 < pages
                else "noop"
            ),
        ),
    )
    builder.row(
        InlineKeyboardButton(text="← Главная", callback_data="menu:main"),
        InlineKeyboardButton(
            text="↻ Обновить",
            callback_data=f"audit:{current_filter}:{page}",
        ),
    )
    return builder.as_markup()


@router.callback_query(F.data.startswith("audit:"))
async def audit_history(callback: CallbackQuery) -> None:
    parts = callback.data.split(":")
    if len(parts) == 2:
        current_filter, raw_page = "all", parts[1]
    else:
        _, current_filter, raw_page = parts
    if current_filter not in AUDIT_FILTERS:
        await callback.answer("Фильтр не найден", show_alert=True)
        return
    await callback.answer()
    page = max(0, int(raw_page))
    title, entity_types = AUDIT_FILTERS[current_filter]
    async with UnitOfWork() as unit_of_work:
        total = await unit_of_work.admin_audit_logs.count(entity_types)
        pages = max(1, math.ceil(total / PAGE_SIZE))
        page = min(page, pages - 1)
        logs = await unit_of_work.admin_audit_logs.list_page(
            offset=page * PAGE_SIZE,
            limit=PAGE_SIZE,
            entity_types=entity_types,
        )
    lines = [
        f"<b>История · {html.escape(title)}</b>",
        f"Записей: {total}",
    ]
    if not logs:
        lines.extend(("", "Действий пока не было."))
    for log in logs:
        action = AUDIT_ACTIONS.get(log.action, log.action)
        lines.extend(
            (
                "",
                f"<b>{html.escape(action)}</b>",
                f"{_order_time(log.created_at)} · админ {log.admin_id}",
                f"Объект: <code>{html.escape(log.entity_id)}</code>",
            )
        )
    await _safe_edit_text(
        callback.message,
        "\n".join(lines),
        reply_markup=_audit_keyboard(current_filter, page, pages),
        parse_mode=ParseMode.HTML,
    )


def calculator_groups_keyboard() -> Any:
    builder = InlineKeyboardBuilder()
    for group in GROUPS:
        builder.button(text=group.title, callback_data=f"cg:{group.code}:0")
    builder.button(text="← Меню", callback_data="menu:main")
    builder.adjust(2, 2, 2, 2, 1, 1)
    return builder.as_markup()


@router.callback_query(F.data == "menu:calculator")
async def calculator_menu(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.answer()
    await callback.message.edit_text(
        "<b>Редактор калькулятора</b>\nВыберите раздел:",
        reply_markup=calculator_groups_keyboard(),
        parse_mode=ParseMode.HTML,
    )


def _items_keyboard(group: str, items: list[dict[str, Any]], page: int) -> Any:
    builder = InlineKeyboardBuilder()
    pages = max(1, math.ceil(len(items) / PAGE_SIZE))
    page = max(0, min(page, pages - 1))
    can_create = group in SIMPLE_GROUPS or group in {"extras", "fabrics"}
    for item in items[page * PAGE_SIZE : (page + 1) * PAGE_SIZE]:
        builder.row(
            InlineKeyboardButton(
                text=f"{item['name']} — {item['value']} {item['unit']}",
                callback_data=f"ci:{group}:{page}:{item['code']}",
            )
        )
    if can_create:
        builder.row(
            InlineKeyboardButton(
                text="＋ Добавить позицию", callback_data=f"ca:{group}"
            )
        )
    builder.row(
        InlineKeyboardButton(
            text="‹",
            callback_data=f"cg:{group}:{page - 1}" if page > 0 else "noop",
        ),
        InlineKeyboardButton(text=f"{page + 1}/{pages}", callback_data="noop"),
        InlineKeyboardButton(
            text="›",
            callback_data=(
                f"cg:{group}:{page + 1}" if page + 1 < pages else "noop"
            ),
        ),
    )
    builder.row(
        InlineKeyboardButton(text="← Разделы", callback_data="menu:calculator")
    )
    return builder.as_markup()


@router.callback_query(F.data.startswith("cg:"))
async def calculator_group(callback: CallbackQuery) -> None:
    _, group, raw_page = callback.data.split(":", 2)
    try:
        items = await get_calculator_group_items(group)
    except KeyError:
        await callback.answer("Раздел не найден", show_alert=True)
        return
    if items is None:
        await callback.answer("Конфигурация не найдена", show_alert=True)
        return
    title = next((item.title for item in GROUPS if item.code == group), group)
    await callback.answer()
    await callback.message.edit_text(
        f"<b>{html.escape(title)}</b>\nВыберите позицию:",
        reply_markup=_items_keyboard(group, items, int(raw_page)),
        parse_mode=ParseMode.HTML,
    )


def _calculator_item_keyboard(
    item: dict[str, Any], *, group: str, page: int
) -> Any:
    builder = InlineKeyboardBuilder()
    builder.button(
        text="Изменить значение",
        callback_data=f"cv:{group}:{page}:{item['code']}",
    )
    if item["can_rename"]:
        builder.button(
            text="Изменить название",
            callback_data=f"cn:{group}:{page}:{item['code']}",
        )
        builder.button(
            text="🗑 Удалить",
            callback_data=f"cd:{group}:{page}:{item['code']}",
        )
    builder.button(text="← К списку", callback_data=f"cg:{group}:{page}")
    builder.adjust(1)
    return builder.as_markup()


@router.callback_query(F.data.startswith("ci:"))
async def calculator_item(callback: CallbackQuery) -> None:
    parts = callback.data.split(":", 3)
    if len(parts) == 4:
        _, group, raw_page, code = parts
    else:
        code = callback.data.removeprefix("ci:")
        group = calculator_group_for_code(code)
        raw_page = "0"
    item = await get_calculator_item(code)
    if item is None:
        await callback.answer("Позиция не найдена", show_alert=True)
        return
    await callback.answer()
    await callback.message.edit_text(
        f"<b>{html.escape(item['name'])}</b>\nТекущее значение: <b>{item['value']} {item['unit']}</b>",
        reply_markup=_calculator_item_keyboard(
            item, group=group, page=int(raw_page)
        ),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data.startswith("cv:") | F.data.startswith("cn:"))
async def request_calculator_change(callback: CallbackQuery, state: FSMContext) -> None:
    is_name = callback.data.startswith("cn:")
    _, group, raw_page, code = callback.data.split(":", 3)
    await state.set_state(
        AdminState.waiting_calculator_name
        if is_name
        else AdminState.waiting_calculator_value
    )
    await state.update_data(
        calculator_code=code,
        calculator_field="name" if is_name else "value",
        calculator_group=group,
        calculator_page=int(raw_page),
    )
    await callback.answer()
    prompt = (
        "Отправьте новое название." if is_name else "Отправьте новое числовое значение."
    )
    prompt_message = await callback.message.answer(
        f"{prompt}\nДля отмены: /cancel"
    )
    await _remember_input_prompt(callback, state, prompt_message)


async def _start_calculator_create(
    callback: CallbackQuery,
    state: FSMContext,
    *,
    group: str,
    extra_category: str | None = None,
) -> None:
    await state.set_state(AdminState.waiting_calculator_create_name)
    await state.update_data(
        calculator_create_group=group,
        calculator_extra_category=extra_category,
    )
    prompt = await callback.message.answer(
        "Введите название новой позиции.\nДля отмены: /cancel"
    )
    await _remember_input_prompt(callback, state, prompt)


@router.callback_query(F.data.startswith("ca:"))
async def request_calculator_create(
    callback: CallbackQuery, state: FSMContext
) -> None:
    group = callback.data.split(":", 1)[1]
    await callback.answer()
    if group != "extras":
        await _start_calculator_create(callback, state, group=group)
        return
    settings = await get_calculator_settings()
    if settings is None:
        await callback.answer("Конфигурация не найдена", show_alert=True)
        return
    builder = InlineKeyboardBuilder()
    for tab in settings.config["tabs"]:
        builder.button(
            text=tab["name"], callback_data=f"cae:{tab['id']}"
        )
    builder.button(text="Отдельная услуга", callback_data="cae:service")
    builder.button(text="Отмена", callback_data="cg:extras:0")
    builder.adjust(2, 2, 2, 1)
    await callback.message.edit_text(
        "<b>Новая дополнительная услуга</b>\n"
        "Выберите, к чему она относится:",
        reply_markup=builder.as_markup(),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data.startswith("cae:"))
async def choose_extra_category(
    callback: CallbackQuery, state: FSMContext
) -> None:
    await callback.answer()
    await _start_calculator_create(
        callback,
        state,
        group="extras",
        extra_category=callback.data.split(":", 1)[1],
    )


@router.message(AdminState.waiting_calculator_create_name)
async def calculator_create_name(
    message: Message, state: FSMContext, bot: Bot
) -> None:
    if not message.text or not 2 <= len(message.text.strip()) <= 100:
        await message.answer("Название должно содержать от 2 до 100 символов.")
        return
    await state.update_data(calculator_create_name=message.text.strip())
    await state.set_state(AdminState.waiting_calculator_create_value)
    data = await state.get_data()
    try:
        await bot.edit_message_text(
            "Введите цену или коэффициент числом.\nДля отмены: /cancel",
            chat_id=data["origin_chat_id"],
            message_id=data["prompt_message_id"],
        )
        await bot.delete_message(message.chat.id, message.message_id)
    except (KeyError, TelegramBadRequest):
        await message.answer("Введите цену или коэффициент числом.")


@router.message(AdminState.waiting_calculator_create_value)
async def calculator_create_value(
    message: Message, state: FSMContext, bot: Bot
) -> None:
    if not message.text:
        await message.answer("Введите числовое значение.")
        return
    data = await state.get_data()
    try:
        item = await create_calculator_item(
            admin_id=message.from_user.id,
            group=data["calculator_create_group"],
            name=data["calculator_create_name"],
            raw_value=message.text,
            extra_category=data.get("calculator_extra_category"),
        )
    except (KeyError, LookupError, ValueError) as exc:
        await message.answer(
            f"Ошибка: {html.escape(str(exc))}\nВведите значение ещё раз или /cancel."
        )
        return
    group = data["calculator_create_group"]
    items = await get_calculator_group_items(group)
    title = next(item.title for item in GROUPS if item.code == group)
    await _finish_text_input(
        message,
        state,
        bot,
        text=(
            f"✅ Добавлено: <b>{html.escape(item['name'])}</b>\n\n"
            f"<b>{html.escape(title)}</b>\nВыберите позицию:"
        ),
        reply_markup=_items_keyboard(group, items or [], 0),
    )


@router.callback_query(F.data.startswith("cd:"))
async def confirm_calculator_delete(callback: CallbackQuery) -> None:
    _, group, raw_page, code = callback.data.split(":", 3)
    item = await get_calculator_item(code)
    if item is None:
        await callback.answer("Позиция не найдена", show_alert=True)
        return
    await callback.answer()
    builder = InlineKeyboardBuilder()
    builder.button(
        text="Удалить позицию",
        callback_data=f"cdok:{group}:{raw_page}:{code}",
    )
    builder.button(
        text="Отмена", callback_data=f"ci:{group}:{raw_page}:{code}"
    )
    builder.adjust(1)
    await callback.message.edit_text(
        f"<b>Удалить «{html.escape(item['name'])}»?</b>\n\n"
        "Позиция исчезнет из калькулятора на сайте.",
        reply_markup=builder.as_markup(),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data.startswith("cdok:"))
async def execute_calculator_delete(callback: CallbackQuery) -> None:
    _, group, raw_page, code = callback.data.split(":", 3)
    try:
        deleted = await delete_calculator_item(
            admin_id=callback.from_user.id, code=code
        )
    except (KeyError, LookupError, ValueError) as exc:
        await callback.answer(str(exc), show_alert=True)
        return
    await callback.answer("Позиция удалена" if deleted else "Позиция не найдена")
    items = await get_calculator_group_items(group)
    await callback.message.edit_text(
        f"<b>{html.escape(next(item.title for item in GROUPS if item.code == group))}</b>\n"
        "Выберите позицию:",
        reply_markup=_items_keyboard(group, items or [], int(raw_page)),
        parse_mode=ParseMode.HTML,
    )


@router.message(AdminState.waiting_calculator_value)
@router.message(AdminState.waiting_calculator_name)
async def save_calculator_change(
    message: Message, state: FSMContext, bot: Bot
) -> None:
    data = await state.get_data()
    code = data.get("calculator_code")
    field = data.get("calculator_field")
    if not code or not field or not message.text:
        await message.answer(
            "Не удалось прочитать значение. Попробуйте ещё раз или отправьте /cancel."
        )
        return

    try:
        after = await save_calculator_item(
            admin_id=message.from_user.id,
            code=code,
            field=field,
            raw_value=message.text,
        )
    except LookupError:
        await message.answer("Конфигурация не найдена.")
        await state.clear()
        return
    except (KeyError, ValueError) as exc:
        await message.answer(
            f"Ошибка: {html.escape(str(exc))}\nПопробуйте ещё раз или отправьте /cancel."
        )
        return

    group = data.get("calculator_group") or calculator_group_for_code(code)
    page = int(data.get("calculator_page", 0))
    await _finish_text_input(
        message,
        state,
        bot,
        text=(
            "✅ Изменения сохранены\n\n"
            f"<b>{html.escape(after['name'])}</b>\n"
            f"Текущее значение: <b>{after['value']} {after['unit']}</b>"
        ),
        reply_markup=_calculator_item_keyboard(
            after, group=group, page=page
        ),
    )


IMAGE_GROUPS = {"main": "Основные", "features": "Преимущества", "cases": "До и после"}


def images_groups_keyboard() -> Any:
    builder = InlineKeyboardBuilder()
    for code, title in IMAGE_GROUPS.items():
        builder.button(text=title, callback_data=f"ig:{code}:0")
    builder.button(text="← Меню", callback_data="menu:main")
    builder.adjust(1)
    return builder.as_markup()


@router.callback_query(F.data == "menu:images")
async def images_menu(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.answer()
    await callback.message.edit_text(
        "<b>Изображения сайта</b>\nВыберите группу:",
        reply_markup=images_groups_keyboard(),
        parse_mode=ParseMode.HTML,
    )


def _images_keyboard(group: str, images: list[SiteImage], page: int) -> Any:
    builder = InlineKeyboardBuilder()
    pages = max(1, math.ceil(len(images) / PAGE_SIZE))
    page = max(0, min(page, pages - 1))
    for image in images[page * PAGE_SIZE : (page + 1) * PAGE_SIZE]:
        builder.row(
            InlineKeyboardButton(text=image.title, callback_data=f"im:{image.id}")
        )
    builder.row(
        InlineKeyboardButton(
            text="‹",
            callback_data=f"ig:{group}:{page - 1}" if page > 0 else "noop",
        ),
        InlineKeyboardButton(text=f"{page + 1}/{pages}", callback_data="noop"),
        InlineKeyboardButton(
            text="›",
            callback_data=(
                f"ig:{group}:{page + 1}" if page + 1 < pages else "noop"
            ),
        ),
    )
    builder.row(
        InlineKeyboardButton(text="← Группы", callback_data="menu:images")
    )
    return builder.as_markup()


@router.callback_query(F.data.startswith("ig:"))
async def images_group(callback: CallbackQuery) -> None:
    _, group, raw_page = callback.data.split(":", 2)
    group_name = IMAGE_GROUPS.get(group)
    if group_name is None:
        await callback.answer("Группа не найдена", show_alert=True)
        return
    images = await get_site_images(group_name)
    await callback.answer()
    await callback.message.edit_text(
        f"<b>{html.escape(group_name)}</b>\nВыберите изображение:",
        reply_markup=_images_keyboard(group, list(images), int(raw_page)),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data.startswith("im:"))
async def request_image(callback: CallbackQuery, state: FSMContext) -> None:
    image_id = int(callback.data.split(":", 1)[1])
    image = await get_site_image(image_id)
    if image is None:
        await callback.answer("Изображение не найдено", show_alert=True)
        return

    group = next(
        (code for code, title in IMAGE_GROUPS.items() if title == image.group_name),
        "main",
    )
    builder = InlineKeyboardBuilder()
    builder.button(
        text="Заменить изображение", callback_data=f"imreplace:{image.id}"
    )
    if image.desktop_url.startswith("http"):
        builder.button(text="Открыть оригинал", url=image.desktop_url)
    builder.button(text="← К списку", callback_data=f"ig:{group}:0")
    builder.adjust(1)
    await callback.answer()
    await callback.message.edit_text(
        f"<b>{html.escape(image.title)}</b>\n"
        f"Раздел: {html.escape(image.group_name)}\n\n"
        f"Телефон: {image.mobile_width} px\n"
        f"Планшет: {image.tablet_width} px\n"
        f"Компьютер: {image.desktop_width} px\n\n"
        f"Alt: {html.escape(image.alt) or 'не задан'}",
        reply_markup=builder.as_markup(),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data.startswith("imreplace:"))
async def replace_image_prompt(
    callback: CallbackQuery, state: FSMContext
) -> None:
    image_id = int(callback.data.split(":", 1)[1])
    image = await get_site_image(image_id)
    if image is None:
        await callback.answer("Изображение не найдено", show_alert=True)
        return

    await state.set_state(AdminState.waiting_image)
    await state.update_data(image_id=image.id)
    await callback.answer()
    preview = await resolve_local_media(image.desktop_url)
    caption = (
        f"<b>{html.escape(image.title)}</b>\n"
        "Отправьте новое изображение как фотографию или графический файл. Бот автоматически создаст WebP 480/768/1200 px.\n"
        "Для отмены: /cancel"
    )
    try:
        if preview:
            await callback.message.answer_photo(
                FSInputFile(preview), caption=caption, parse_mode=ParseMode.HTML
            )
        elif image.desktop_url.startswith("http"):
            await callback.message.answer_photo(
                image.desktop_url, caption=caption, parse_mode=ParseMode.HTML
            )
        else:
            await callback.message.answer(caption, parse_mode=ParseMode.HTML)
    except OSError, TelegramAPIError:
        await callback.message.answer(caption, parse_mode=ParseMode.HTML)


@router.message(AdminState.waiting_image, F.photo | F.document)
async def save_image(message: Message, state: FSMContext, bot: Bot) -> None:
    data = await state.get_data()
    image_id = data.get("image_id")
    if not image_id:
        await state.clear()
        await message.answer("Слот изображения не найден.")
        return

    buffer = io.BytesIO()
    downloadable = message.photo[-1] if message.photo else message.document
    await bot.download(downloadable, destination=buffer)
    try:
        title, old_paths = await replace_site_image(
            image_id=int(image_id),
            data=buffer.getvalue(),
            admin_id=message.from_user.id,
        )
        await delete_media_files(old_paths)
    except LookupError:
        await state.clear()
        await message.answer("Слот изображения не найден.")
        return
    except MediaValidationError as exc:
        await message.answer(f"Ошибка изображения: {html.escape(str(exc))}")
        return

    await state.clear()
    await message.answer(
        f"✅ Изображение «{html.escape(title)}» обновлено.",
        reply_markup=images_groups_keyboard(),
        parse_mode=ParseMode.HTML,
    )


@router.message(AdminState.waiting_image)
async def require_photo(message: Message) -> None:
    await message.answer(
        "Отправьте изображение как фотографию или графический файл либо используйте /cancel."
    )
