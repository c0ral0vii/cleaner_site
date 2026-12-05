from __future__ import annotations

import re
from typing import Any
from urllib.parse import quote, urlparse

from src.backend.dao import UnitOfWork
from src.db.models import SiteContacts

CONTACT_FIELDS = {
    "phone": "Телефон",
    "telegram_username": "Telegram",
    "instagram_url": "Instagram",
    "yandex_maps_url": "Адрес в Яндекс Картах",
    "yandex_reviews_url": "Отзывы в Яндекс Картах",
}


def _normalize_phone(value: str) -> str:
    digits = re.sub(r"\D", "", value)
    if len(digits) != 12 or not digits.startswith("375"):
        raise ValueError("Введите белорусский номер в формате +375 XX XXX XX XX")
    return f"+{digits}"


def _normalize_telegram(value: str) -> str:
    username = value.strip()
    if "t.me/" in username:
        username = urlparse(
            username if "://" in username else f"https://{username}"
        ).path.strip("/").split("/", 1)[0]
    username = username.removeprefix("@").strip()
    if not re.fullmatch(r"[A-Za-z0-9_]{5,32}", username):
        raise ValueError("Введите Telegram username, например @igortv21")
    return username


def _normalize_instagram(value: str) -> str:
    raw_value = value.strip()
    if not raw_value:
        raise ValueError("Введите ссылку или Instagram username")
    if "/" not in raw_value and not raw_value.startswith("http"):
        username = raw_value.removeprefix("@")
        raw_value = f"https://www.instagram.com/{username}"
    elif "://" not in raw_value:
        raw_value = f"https://{raw_value}"

    parsed = urlparse(raw_value)
    if parsed.scheme != "https" or parsed.hostname not in {
        "instagram.com",
        "www.instagram.com",
    }:
        raise ValueError("Разрешена только HTTPS-ссылка на instagram.com")
    username = parsed.path.strip("/").split("/", 1)[0]
    if not re.fullmatch(r"[A-Za-z0-9._]{1,30}", username):
        raise ValueError("Некорректный Instagram username")
    return f"https://www.instagram.com/{username}"


def _normalize_yandex_maps(value: str) -> str:
    raw_value = value.strip()
    if "://" not in raw_value:
        raw_value = f"https://{raw_value}"
    parsed = urlparse(raw_value)
    hostname = (parsed.hostname or "").lower()
    is_yandex = (
        hostname == "yandex.com"
        or hostname.startswith("yandex.")
        or hostname.startswith("www.yandex.")
    )
    if (
        parsed.scheme != "https"
        or not is_yandex
        or not parsed.path.startswith("/maps")
    ):
        raise ValueError(
            "Введите HTTPS-ссылку на объект в Яндекс Картах"
        )
    return raw_value


def normalize_contact(field: str, value: str) -> str:
    if field == "phone":
        return _normalize_phone(value)
    if field == "telegram_username":
        return _normalize_telegram(value)
    if field == "instagram_url":
        return _normalize_instagram(value)
    if field in {"yandex_maps_url", "yandex_reviews_url"}:
        return _normalize_yandex_maps(value)
    raise KeyError(field)


def format_phone(phone: str) -> str:
    digits = re.sub(r"\D", "", phone)
    if len(digits) != 12:
        return phone
    return f"+{digits[:3]} ({digits[3:5]}) {digits[5:8]}-{digits[8:10]}-{digits[10:]}"


def contacts_to_dict(contacts: SiteContacts) -> dict[str, Any]:
    phone_digits = re.sub(r"\D", "", contacts.phone)
    instagram_username = urlparse(contacts.instagram_url).path.strip("/").split(
        "/", 1
    )[0]
    return {
        "phone": contacts.phone,
        "phone_display": format_phone(contacts.phone),
        "phone_url": f"tel:{contacts.phone}",
        "whatsapp_url": f"https://wa.me/{phone_digits}",
        "viber_url": f"viber://chat?number={quote(contacts.phone)}",
        "telegram_username": contacts.telegram_username,
        "telegram_url": f"https://t.me/{contacts.telegram_username}",
        "instagram_url": contacts.instagram_url,
        "instagram_username": instagram_username,
        "yandex_maps_url": contacts.yandex_maps_url,
        "yandex_reviews_url": contacts.yandex_reviews_url,
        "version": contacts.version,
    }


async def get_site_contacts() -> SiteContacts | None:
    async with UnitOfWork() as unit_of_work:
        return await unit_of_work.site_contacts.get_contacts()


async def save_site_contact(
    *, admin_id: int, field: str, raw_value: str
) -> SiteContacts:
    value = normalize_contact(field, raw_value)
    async with UnitOfWork() as unit_of_work:
        contacts = await unit_of_work.site_contacts.get_contacts(for_update=True)
        if contacts is None:
            raise LookupError("Контакты сайта не инициализированы")
        before = {field: getattr(contacts, field)}
        unit_of_work.site_contacts.update_field(contacts, field, value)
        unit_of_work.admin_audit_logs.create(
            admin_id=admin_id,
            action=f"site_contacts.{field}.update",
            entity_type="site_contacts",
            entity_id="1",
            before_data=before,
            after_data={field: value},
        )
        await unit_of_work.commit()
        return contacts
