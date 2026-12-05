from __future__ import annotations

import pytest

from src.services.calculator import update_calculator_item


def calculator_config() -> dict:
    return {
        "minimum_order": 100,
        "tabs": [{"id": "chair", "name": "Кресло"}],
        "sofa_types": [],
        "sofa_prices": {},
        "sofa_meters": [],
        "chair_kinds": [{"id": "soft", "name": "Мягкое", "price": 50}],
        "stool_kinds": [],
        "pouf_kinds": [],
        "mattress_sizes": [],
        "pillow_sizes": [],
        "extras": {},
        "standalone_services": [],
        "quick_sets": [
            {
                "id": "cat_sofa",
                "name": "Кот пометил диван",
                "subtitle": "Прямой 2 м + запах",
                "icon": "🐱",
                "price": 160,
            }
        ],
        "fabrics": [],
    }


def test_update_calculator_item_keeps_original_config_unchanged() -> None:
    config = calculator_config()

    updated, before, after = update_calculator_item(
        config, "item|chair_kinds|soft", "value", "75,5"
    )

    assert config["chair_kinds"][0]["price"] == 50
    assert updated["chair_kinds"][0]["price"] == 75.5
    assert before["value"] == 50
    assert after["value"] == 75.5


def test_update_quick_set_visible_fields() -> None:
    config = calculator_config()

    updated, _, after = update_calculator_item(
        config, "quick|cat_sofa", "subtitle", "  Диван 2,3 м   + запах  "
    )

    assert config["quick_sets"][0]["subtitle"] == "Прямой 2 м + запах"
    assert updated["quick_sets"][0]["subtitle"] == "Диван 2,3 м + запах"
    assert after["subtitle"] == "Диван 2,3 м + запах"


@pytest.mark.parametrize("value", ["0", "-1", "not-a-number"])
def test_update_calculator_item_rejects_invalid_number(value: str) -> None:
    with pytest.raises(ValueError):
        update_calculator_item(
            calculator_config(), "setting|minimum_order", "value", value
        )
