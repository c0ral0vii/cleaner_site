from __future__ import annotations

import pytest

from src.services.contacts import format_phone, normalize_contact


def test_normalize_site_contacts() -> None:
    assert normalize_contact("phone", "+375 29 173 0180") == "+375291730180"
    assert normalize_contact("telegram_username", "@igortv21") == "igortv21"
    assert normalize_contact(
        "instagram_url",
        "https://www.instagram.com/himchistkadivana_minsk/",
    ) == "https://www.instagram.com/himchistkadivana_minsk"
    assert normalize_contact(
        "yandex_maps_url",
        "https://yandex.by/maps/org/example/123/",
    ) == "https://yandex.by/maps/org/example/123/"
    assert format_phone("+375291730180") == "+375 (29) 173-01-80"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("phone", "+375 29 123"),
        ("telegram_username", "bad username"),
        ("instagram_url", "https://example.com/account"),
        ("yandex_reviews_url", "https://example.com/reviews"),
    ],
)
def test_reject_invalid_site_contacts(field: str, value: str) -> None:
    with pytest.raises(ValueError):
        normalize_contact(field, value)
