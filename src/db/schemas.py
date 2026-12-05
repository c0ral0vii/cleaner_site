from __future__ import annotations

import re
from datetime import datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

OrderSource = Literal[
    "calculator",
    "photo_calculation",
    "phone_photo_estimate",
    "final_photo_form",
    "quick_order",
]
ReplyChannel = Literal["telegram", "viber", "call"]


class OrderPayload(BaseModel):
    source: OrderSource
    reply_channel: ReplyChannel
    name: str | None = Field(default=None, max_length=100)
    phone: str = Field(min_length=7, max_length=32)
    comment: str | None = Field(default=None, max_length=2_000)
    summary: str = Field(min_length=1, max_length=10_000)
    total: Decimal | None = Field(default=None, ge=0)
    currency: str = Field(default="BYN", pattern=r"^[A-Z]{3}$")
    items: list[dict[str, Any]] = Field(default_factory=list, max_length=100)
    consent: Literal[True]

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        digits = re.sub(r"\D", "", value)
        if len(digits) != 12 or not digits.startswith("375"):
            raise ValueError("ожидается белорусский номер в формате +375")
        return value.strip()


class AttachmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    original_name: str
    content_type: str
    size: int
    url: str


class OrderCreated(BaseModel):
    id: int
    status: str
    created_at: datetime


class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source: str
    reply_channel: str
    name: str | None
    phone: str
    comment: str | None
    summary: str
    total: Decimal | None
    currency: str
    items: list[dict[str, Any]]
    status: str
    notification_status: str
    created_at: datetime


class SiteImageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    key: str
    title: str
    group: str
    media_type: str
    alt: str
    caption_title: str
    caption_text: str
    mobile_url: str
    mobile_width: int
    tablet_url: str
    tablet_width: int
    desktop_url: str
    desktop_width: int


class SiteContactsRead(BaseModel):
    phone: str
    phone_display: str
    phone_url: str
    whatsapp_url: str
    viber_url: str
    telegram_username: str
    telegram_url: str
    instagram_url: str
    instagram_username: str
    yandex_maps_url: str
    yandex_reviews_url: str
    version: int


class SiteConfigRead(BaseModel):
    calculator: dict[str, Any]
    calculator_version: int
    contacts: SiteContactsRead
    images: list[SiteImageRead]
