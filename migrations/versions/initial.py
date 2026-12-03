"""Create initial schema and seed data.

Revision ID: 20261202_01
Revises:
Create Date: 2026-12-02
"""

from collections.abc import Sequence
from typing import Any

import sqlalchemy as sa
from alembic import op

revision: str = "20261202_01"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


DEFAULT_CALCULATOR_CONFIG: dict[str, Any] = {
    "minimum_order": 100,
    "tabs": [
        {"id": "sofa", "icon": "c-sofa", "name": "Диван"},
        {"id": "chair", "icon": "c-chair", "name": "Кресло"},
        {"id": "stool", "icon": "c-stool", "name": "Стул"},
        {"id": "pouf", "icon": "c-pouf", "name": "Пуфик"},
        {"id": "mattress", "icon": "c-mattress", "name": "Матрас"},
        {"id": "pillow", "icon": "c-pillow", "name": "Подушка"},
    ],
    "sofa_types": [
        {"id": "direct", "name": "Прямой"},
        {"id": "corner", "name": "Угловой"},
        {"id": "accordion", "name": "Аккордеон"},
    ],
    "sofa_meters": [
        {"id": "m15", "label": "до 1,5 м"},
        {"id": "m2", "label": "до 2 м"},
        {"id": "m23", "label": "до 2,3 м"},
        {"id": "m27", "label": "до 2,7 м"},
        {"id": "m3", "label": "до 3 м"},
        {"id": "m3p", "label": "более 3 м"},
    ],
    "sofa_prices": {
        "direct": {
            "m15": 100,
            "m2": 130,
            "m23": 150,
            "m27": 180,
            "m3": 200,
            "m3p": 220,
        },
        "corner": {"m2": 120, "m23": 150, "m27": 160, "m3": 180, "m3p": 220},
        "accordion": {
            "m15": 100,
            "m2": 130,
            "m23": 150,
            "m27": 180,
            "m3": 200,
            "m3p": 220,
        },
    },
    "fabrics": [
        {"id": "std", "name": "Стандарт (рогожка, шенилл)", "coef": 1},
        {"id": "velour", "name": "Велюр", "coef": 1},
        {"id": "suede", "name": "Искусственная замша", "coef": 1.5},
        {"id": "flock", "name": "Флок / шерсть / хлопок", "coef": 2},
        {"id": "unknown", "name": "Не знаю / уточним по фото", "coef": 1},
    ],
    "chair_kinds": [
        {"id": "soft", "name": "Мягкое", "price": 50},
        {"id": "bed", "name": "Кресло-кровать", "price": 80},
        {"id": "office", "name": "Офисное", "price": 30},
    ],
    "stool_kinds": [
        {"id": "back", "name": "Со спинкой", "price": 20},
        {"id": "noback", "name": "Без спинки", "price": 15},
    ],
    "pouf_kinds": [
        {"id": "p40", "name": "40×40 см", "price": 15},
        {"id": "p80", "name": "80×80 см", "price": 25},
    ],
    "mattress_sizes": [
        {"id": "kids", "name": "Детский", "price": 50},
        {"id": "90", "name": "90×200", "price": 50},
        {"id": "120", "name": "120×200", "price": 70},
        {"id": "140", "name": "140×200", "price": 90},
        {"id": "160", "name": "160×200", "price": 110},
        {"id": "180", "name": "180×200", "price": 130},
        {"id": "200", "name": "200×200", "price": 150},
    ],
    "pillow_sizes": [
        {"id": "10", "name": "Маленькая", "price": 10},
        {"id": "15", "name": "Средняя", "price": 15},
        {"id": "20", "name": "Большая", "price": 20},
    ],
    "extras": {
        "sofa": [
            {
                "id": "smell",
                "name": "Удаление запаха",
                "price": 30,
                "qtyRule": "capped",
            },
            {
                "id": "pillows",
                "name": "Чистка подушек",
                "price": 20,
                "qtyRule": "unlimited",
            },
        ],
        "chair": [
            {"id": "smell", "name": "Удаление запаха", "price": 30, "qtyRule": "capped"}
        ],
        "stool": [
            {"id": "smell", "name": "Удаление запаха", "price": 10, "qtyRule": "capped"}
        ],
        "pouf": [
            {"id": "smell", "name": "Удаление запаха", "price": 10, "qtyRule": "capped"}
        ],
        "mattress": [
            {
                "id": "smell",
                "name": "Удаление запаха",
                "price": 30,
                "qtyRule": "capped",
            },
            {
                "id": "bleach",
                "name": "Отбеливание ткани",
                "price": 30,
                "qtyRule": "capped",
            },
        ],
        "pillow": [
            {"id": "smell", "name": "Удаление запаха", "price": 10, "qtyRule": "capped"}
        ],
    },
    "standalone_services": [
        {
            "id": "pet_hair",
            "name": "Удаление шерсти",
            "price": 20,
            "price_prefix": "от",
        },
        {
            "id": "tufting",
            "name": "Каретная стяжка",
            "price": 1.5,
            "price_suffix": "коэф.",
        },
        {
            "id": "old_stain",
            "name": "Сложное застарелое пятно",
            "price": 20,
            "price_prefix": "+",
        },
    ],
}


def _site_images() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = [
        {
            "key": "hero_process_poster",
            "title": "Постер видео процесса",
            "group_name": "Основные",
            "alt": "Процесс химчистки",
            "mobile_url": "/assets/hero-process-poster-360.webp",
            "mobile_width": 360,
            "tablet_url": "/assets/hero-process-poster-360.webp",
            "tablet_width": 360,
            "desktop_url": "/assets/hero-process-poster-360.webp",
            "desktop_width": 360,
        },
        {
            "key": "feature_drying",
            "title": "Преимущество: турбосушка",
            "group_name": "Преимущества",
            "alt": "Турбосушка дивана за 2 часа",
            "mobile_url": "/assets/feature-drying-480.webp",
            "tablet_url": "/assets/feature-drying-768.webp",
            "desktop_url": "/assets/feature-drying-1200.webp",
        },
        {
            "key": "feature_smell",
            "title": "Преимущество: удаление запахов",
            "group_name": "Преимущества",
            "alt": "Мастер вымывает загрязнения и запах экстрактором",
            "mobile_url": "/assets/feature-smell-480.webp",
            "tablet_url": "/assets/feature-smell-768.webp",
            "desktop_url": "/assets/feature-smell-1200.webp",
        },
        {
            "key": "feature_stains",
            "title": "Преимущество: удаление пятен",
            "group_name": "Преимущества",
            "alt": "Удаление сложных пятен профессиональной насадкой",
            "mobile_url": "/assets/feature-stains-480.webp",
            "tablet_url": "/assets/feature-stains-768.webp",
            "desktop_url": "/assets/feature-stains-1200.webp",
        },
        {
            "key": "phone_chat",
            "title": "Пример переписки",
            "group_name": "Основные",
            "alt": "Пример переписки в мессенджере",
            "mobile_url": "/assets/phone-chat-320.webp",
            "mobile_width": 320,
            "tablet_url": "/assets/phone-chat-640.webp",
            "tablet_width": 640,
            "desktop_url": "/assets/phone-chat-960.webp",
            "desktop_width": 960,
        },
    ]
    case_photos = [
        "photo-1555041469-a586c61ea9bc",
        "photo-1493663284031-b7e3aefcae8e",
        "photo-1567016432779-094069958ea5",
        "photo-1550581190-9c1c48d21d6c",
        "photo-1631049307264-da0ec9d70304",
        "photo-1581578731548-c64695cc6952",
        "photo-1540574163026-643ea20ade25",
        "photo-1505693416388-ac5ce068fe85",
        "photo-1586023492125-27b2c045efd7",
    ]
    for index, photo_id in enumerate(case_photos, start=1):
        base = f"https://images.unsplash.com/{photo_id}?q=80&auto=format&fit=crop"
        for state, title in (("before", "до"), ("after", "после")):
            rows.append(
                {
                    "key": f"case_{index}_{state}",
                    "title": f"Работа {index}: {title}",
                    "group_name": "До и после",
                    "alt": f"Пример работы {index}, {title}",
                    "mobile_url": f"{base}&w=480",
                    "tablet_url": f"{base}&w=768",
                    "desktop_url": f"{base}&w=1200",
                }
            )
    for sort_order, row in enumerate(rows):
        row.setdefault("mobile_width", 480)
        row.setdefault("tablet_width", 768)
        row.setdefault("desktop_width", 1200)
        row["sort_order"] = sort_order
    return rows


def upgrade() -> None:
    op.create_table(
        "admin_audit_log",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("admin_id", sa.Integer(), nullable=False),
        sa.Column("action", sa.String(length=100), nullable=False),
        sa.Column("entity_type", sa.String(length=50), nullable=False),
        sa.Column("entity_id", sa.String(length=100), nullable=False),
        sa.Column("before_data", sa.JSON(), nullable=True),
        sa.Column("after_data", sa.JSON(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_admin_audit_log_action", "admin_audit_log", ["action"])
    op.create_index("ix_admin_audit_log_admin_id", "admin_audit_log", ["admin_id"])
    op.create_index(
        "ix_admin_audit_log_entity_type", "admin_audit_log", ["entity_type"]
    )

    op.create_table(
        "calculator_settings",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("config", sa.JSON(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "orders",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("source", sa.String(length=50), nullable=False),
        sa.Column("reply_channel", sa.String(length=20), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=True),
        sa.Column("phone", sa.String(length=32), nullable=False),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("total", sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("items", sa.JSON(), nullable=False),
        sa.Column("consent", sa.Boolean(), nullable=False),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("notification_status", sa.String(length=30), nullable=False),
        sa.Column("notification_attempts", sa.Integer(), nullable=False),
        sa.Column("notification_error", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    for column in (
        "created_at",
        "notification_status",
        "phone",
        "reply_channel",
        "source",
        "status",
    ):
        op.create_index(f"ix_orders_{column}", "orders", [column])

    op.create_table(
        "site_images",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("key", sa.String(length=100), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("group_name", sa.String(length=50), nullable=False),
        sa.Column("alt", sa.String(length=300), nullable=False),
        sa.Column("mobile_url", sa.String(length=500), nullable=False),
        sa.Column("mobile_width", sa.Integer(), nullable=False),
        sa.Column("tablet_url", sa.String(length=500), nullable=False),
        sa.Column("tablet_width", sa.Integer(), nullable=False),
        sa.Column("desktop_url", sa.String(length=500), nullable=False),
        sa.Column("desktop_width", sa.Integer(), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_site_images_group_name", "site_images", ["group_name"])
    op.create_index("ix_site_images_key", "site_images", ["key"], unique=True)

    op.create_table(
        "order_attachments",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("order_id", sa.Integer(), nullable=False),
        sa.Column("original_name", sa.String(length=255), nullable=False),
        sa.Column("content_type", sa.String(length=100), nullable=False),
        sa.Column("storage_path", sa.String(length=500), nullable=False),
        sa.Column("size", sa.Integer(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["order_id"], ["orders.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("storage_path"),
    )
    op.create_index("ix_order_attachments_order_id", "order_attachments", ["order_id"])

    site_images = sa.table(
        "site_images",
        sa.column("key", sa.String()),
        sa.column("title", sa.String()),
        sa.column("group_name", sa.String()),
        sa.column("alt", sa.String()),
        sa.column("mobile_url", sa.String()),
        sa.column("mobile_width", sa.Integer()),
        sa.column("tablet_url", sa.String()),
        sa.column("tablet_width", sa.Integer()),
        sa.column("desktop_url", sa.String()),
        sa.column("desktop_width", sa.Integer()),
        sa.column("sort_order", sa.Integer()),
    )
    calculator_settings = sa.table(
        "calculator_settings",
        sa.column("id", sa.Integer()),
        sa.column("config", sa.JSON()),
        sa.column("version", sa.Integer()),
    )
    op.bulk_insert(
        calculator_settings,
        [{"id": 1, "config": DEFAULT_CALCULATOR_CONFIG, "version": 1}],
    )
    op.bulk_insert(site_images, _site_images())


def downgrade() -> None:
    op.drop_index("ix_order_attachments_order_id", table_name="order_attachments")
    op.drop_table("order_attachments")
    op.drop_index("ix_site_images_key", table_name="site_images")
    op.drop_index("ix_site_images_group_name", table_name="site_images")
    op.drop_table("site_images")
    for column in (
        "status",
        "source",
        "reply_channel",
        "phone",
        "notification_status",
        "created_at",
    ):
        op.drop_index(f"ix_orders_{column}", table_name="orders")
    op.drop_table("orders")
    op.drop_table("calculator_settings")
    op.drop_index("ix_admin_audit_log_entity_type", table_name="admin_audit_log")
    op.drop_index("ix_admin_audit_log_admin_id", table_name="admin_audit_log")
    op.drop_index("ix_admin_audit_log_action", table_name="admin_audit_log")
    op.drop_table("admin_audit_log")
