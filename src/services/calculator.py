from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Any
from uuid import uuid4

from src.backend.dao import UnitOfWork
from src.db.models import CalculatorSettings


@dataclass(frozen=True, slots=True)
class CalculatorGroup:
    code: str
    title: str


GROUPS = (
    CalculatorGroup("quick_sets", "Быстрые наборы"),
    CalculatorGroup("sofa", "Диваны"),
    CalculatorGroup("chair", "Кресла"),
    CalculatorGroup("stool", "Стулья"),
    CalculatorGroup("pouf", "Пуфики"),
    CalculatorGroup("mattress", "Матрасы"),
    CalculatorGroup("pillow", "Подушки"),
    CalculatorGroup("extras", "Дополнительные услуги"),
    CalculatorGroup("fabrics", "Коэффициенты тканей"),
    CalculatorGroup("settings", "Общие настройки"),
)

SIMPLE_GROUPS = {
    "chair": "chair_kinds",
    "stool": "stool_kinds",
    "pouf": "pouf_kinds",
    "mattress": "mattress_sizes",
    "pillow": "pillow_sizes",
}


def _find(items: list[dict[str, Any]], item_id: str) -> dict[str, Any]:
    for item in items:
        if item.get("id") == item_id:
            return item
    raise KeyError(item_id)


def list_editable_items(config: dict[str, Any], group: str) -> list[dict[str, Any]]:
    if group == "quick_sets":
        return [
            {
                "code": f"quick|{item['id']}",
                "name": item["name"],
                "value": item["price"],
                "unit": "BYN",
                "subtitle": item.get("subtitle", ""),
                "icon": item.get("icon", "⚡"),
                "can_rename": True,
            }
            for item in config.get("quick_sets", [])
        ]

    if group == "sofa":
        result: list[dict[str, Any]] = []
        for sofa_type in config["sofa_types"]:
            prices = config["sofa_prices"].get(sofa_type["id"], {})
            for meter in config["sofa_meters"]:
                if meter["id"] in prices:
                    result.append(
                        {
                            "code": f"sofa|{sofa_type['id']}|{meter['id']}",
                            "name": f"{sofa_type['name']} · {meter['label']}",
                            "value": prices[meter["id"]],
                            "unit": "BYN",
                            "can_rename": False,
                        }
                    )
        return result

    if group in SIMPLE_GROUPS:
        return [
            {
                "code": f"item|{SIMPLE_GROUPS[group]}|{item['id']}",
                "name": item["name"],
                "value": item["price"],
                "unit": "BYN",
                "can_rename": True,
            }
            for item in config[SIMPLE_GROUPS[group]]
        ]

    if group == "extras":
        result = []
        tab_names = {item["id"]: item["name"] for item in config["tabs"]}
        for category, items in config["extras"].items():
            for item in items:
                result.append(
                    {
                        "code": f"extra|{category}|{item['id']}",
                        "name": f"{tab_names.get(category, category)} · {item['name']}",
                        "value": item["price"],
                        "unit": "BYN",
                        "can_rename": True,
                    }
                )
        for item in config.get("standalone_services", []):
            result.append(
                {
                    "code": f"service|{item['id']}",
                    "name": item["name"],
                    "value": item["price"],
                    "unit": item.get("price_suffix", "BYN"),
                    "prefix": item.get("price_prefix", ""),
                    "can_rename": True,
                }
            )
        return result

    if group == "fabrics":
        return [
            {
                "code": f"fabric|{item['id']}",
                "name": item["name"],
                "value": item["coef"],
                "unit": "коэффициент",
                "can_rename": True,
            }
            for item in config["fabrics"]
        ]

    if group == "settings":
        return [
            {
                "code": "setting|minimum_order",
                "name": "Минимальная сумма заказа",
                "value": config["minimum_order"],
                "unit": "BYN",
                "can_rename": False,
            }
        ]
    raise KeyError(group)


def get_editable_item(config: dict[str, Any], code: str) -> dict[str, Any]:
    for group in GROUPS:
        for item in list_editable_items(config, group.code):
            if item["code"] == code:
                return item
    raise KeyError(code)


def _number(raw_value: str) -> int | float:
    try:
        number = Decimal(raw_value.replace(",", "."))
    except InvalidOperation as exc:
        raise ValueError("Введите число") from exc
    if number <= 0 or number > 1_000_000:
        raise ValueError("Значение должно быть больше нуля")
    return int(number) if number == number.to_integral() else float(number)


def update_calculator_item(
    config: dict[str, Any], code: str, field: str, raw_value: str
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    updated = deepcopy(config)
    before = get_editable_item(config, code)
    parts = code.split("|")

    if field == "value":
        value = _number(raw_value)
        if parts[0] == "sofa":
            updated["sofa_prices"][parts[1]][parts[2]] = value
        elif parts[0] == "item":
            _find(updated[parts[1]], parts[2])["price"] = value
        elif parts[0] == "extra":
            _find(updated["extras"][parts[1]], parts[2])["price"] = value
        elif parts[0] == "service":
            _find(updated["standalone_services"], parts[1])["price"] = value
        elif parts[0] == "fabric":
            _find(updated["fabrics"], parts[1])["coef"] = value
        elif parts[0] == "quick":
            _find(updated["quick_sets"], parts[1])["price"] = value
        elif parts[0] == "setting" and parts[1] == "minimum_order":
            updated["minimum_order"] = value
        else:
            raise KeyError(code)
    elif field == "name":
        name = raw_value.strip()
        if not 2 <= len(name) <= 100:
            raise ValueError("Название должно содержать от 2 до 100 символов")
        if parts[0] == "item":
            _find(updated[parts[1]], parts[2])["name"] = name
        elif parts[0] == "extra":
            _find(updated["extras"][parts[1]], parts[2])["name"] = name
        elif parts[0] == "service":
            _find(updated["standalone_services"], parts[1])["name"] = name
        elif parts[0] == "fabric":
            _find(updated["fabrics"], parts[1])["name"] = name
        elif parts[0] == "quick":
            _find(updated["quick_sets"], parts[1])["name"] = name
        else:
            raise ValueError(
                "Название этой позиции изменяется через структуру калькулятора"
            )
    elif field in {"subtitle", "icon"} and parts[0] == "quick":
        value = " ".join(raw_value.split())
        limit = 100 if field == "subtitle" else 8
        if not 1 <= len(value) <= limit:
            raise ValueError(f"Текст должен содержать от 1 до {limit} символов")
        _find(updated["quick_sets"], parts[1])[field] = value
    else:
        raise ValueError("Неизвестное поле")

    return updated, before, get_editable_item(updated, code)


async def get_calculator_settings() -> CalculatorSettings | None:
    async with UnitOfWork() as unit_of_work:
        return await unit_of_work.calculator_settings.get_settings()


async def get_calculator_group_items(
    group: str,
) -> list[dict[str, Any]] | None:
    settings = await get_calculator_settings()
    if settings is None:
        return None
    return list_editable_items(settings.config, group)


async def get_calculator_item(code: str) -> dict[str, Any] | None:
    settings = await get_calculator_settings()
    if settings is None:
        return None
    try:
        return get_editable_item(settings.config, code)
    except KeyError:
        return None


async def save_calculator_item(
    *, admin_id: int, code: str, field: str, raw_value: str
) -> dict[str, Any]:
    async with UnitOfWork() as unit_of_work:
        settings = await unit_of_work.calculator_settings.get_settings(
            for_update=True
        )
        if settings is None:
            raise LookupError("Конфигурация не найдена")

        updated, before, after = update_calculator_item(
            settings.config, code, field, raw_value
        )
        unit_of_work.calculator_settings.update_config(settings, updated)
        unit_of_work.admin_audit_logs.create(
            admin_id=admin_id,
            action=f"calculator.{field}.update",
            entity_type="calculator_item",
            entity_id=code,
            before_data=before,
            after_data=after,
        )
        await unit_of_work.commit()
        return after


def calculator_group_for_code(code: str) -> str:
    parts = code.split("|")
    if parts[0] == "item":
        return next(
            group for group, config_key in SIMPLE_GROUPS.items()
            if config_key == parts[1]
        )
    if parts[0] in {"extra", "service"}:
        return "extras"
    if parts[0] == "fabric":
        return "fabrics"
    if parts[0] == "sofa":
        return "sofa"
    if parts[0] == "setting":
        return "settings"
    if parts[0] == "quick":
        return "quick_sets"
    raise KeyError(code)


async def create_calculator_item(
    *,
    admin_id: int,
    group: str,
    name: str,
    raw_value: str,
    extra_category: str | None = None,
) -> dict[str, Any]:
    clean_name = name.strip()
    if not 2 <= len(clean_name) <= 100:
        raise ValueError("Название должно содержать от 2 до 100 символов")
    value = _number(raw_value)
    item_id = uuid4().hex[:10]

    async with UnitOfWork() as unit_of_work:
        settings = await unit_of_work.calculator_settings.get_settings(
            for_update=True
        )
        if settings is None:
            raise LookupError("Конфигурация не найдена")
        updated = deepcopy(settings.config)

        if group == "quick_sets":
            item = {
                "id": item_id,
                "name": clean_name,
                "subtitle": "Быстрый набор",
                "icon": "⚡",
                "price": value,
            }
            updated.setdefault("quick_sets", []).append(item)
            code = f"quick|{item_id}"
        elif group in SIMPLE_GROUPS:
            item = {"id": item_id, "name": clean_name, "price": value}
            updated[SIMPLE_GROUPS[group]].append(item)
            code = f"item|{SIMPLE_GROUPS[group]}|{item_id}"
        elif group == "fabrics":
            item = {"id": item_id, "name": clean_name, "coef": value}
            updated["fabrics"].append(item)
            code = f"fabric|{item_id}"
        elif group == "extras" and extra_category == "service":
            item = {"id": item_id, "name": clean_name, "price": value}
            updated.setdefault("standalone_services", []).append(item)
            code = f"service|{item_id}"
        elif (
            group == "extras"
            and extra_category is not None
            and extra_category in updated["extras"]
        ):
            item = {
                "id": item_id,
                "name": clean_name,
                "price": value,
                "qtyRule": "capped",
            }
            updated["extras"][extra_category].append(item)
            code = f"extra|{extra_category}|{item_id}"
        else:
            raise ValueError("В этот раздел нельзя добавлять позиции")

        after = get_editable_item(updated, code)
        unit_of_work.calculator_settings.update_config(settings, updated)
        unit_of_work.admin_audit_logs.create(
            admin_id=admin_id,
            action="calculator.item.create",
            entity_type="calculator_item",
            entity_id=code,
            before_data=None,
            after_data=after,
        )
        await unit_of_work.commit()
        return after


async def delete_calculator_item(*, admin_id: int, code: str) -> bool:
    parts = code.split("|")
    async with UnitOfWork() as unit_of_work:
        settings = await unit_of_work.calculator_settings.get_settings(
            for_update=True
        )
        if settings is None:
            raise LookupError("Конфигурация не найдена")
        updated = deepcopy(settings.config)
        before = get_editable_item(updated, code)

        if parts[0] == "item":
            items = updated[parts[1]]
        elif parts[0] == "extra":
            items = updated["extras"][parts[1]]
        elif parts[0] == "service":
            items = updated["standalone_services"]
        elif parts[0] == "fabric":
            items = updated["fabrics"]
        elif parts[0] == "quick":
            items = updated["quick_sets"]
        else:
            raise ValueError("Системную позицию нельзя удалить")
        if parts[0] != "quick" and len(items) <= 1:
            raise ValueError("В разделе должна остаться хотя бы одна позиция")
        item_id = parts[-1]
        original_length = len(items)
        items[:] = [item for item in items if item["id"] != item_id]
        if len(items) == original_length:
            return False

        unit_of_work.calculator_settings.update_config(settings, updated)
        unit_of_work.admin_audit_logs.create(
            admin_id=admin_id,
            action="calculator.item.delete",
            entity_type="calculator_item",
            entity_id=code,
            before_data=before,
            after_data=None,
        )
        await unit_of_work.commit()
        return True
