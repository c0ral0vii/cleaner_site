from __future__ import annotations

import pytest
from fastapi import HTTPException

from src.backend.v1.contact_links import call, viber


async def test_contact_link_redirects() -> None:
    call_response = await call("375291730180")
    viber_response = await viber("375291730180")

    assert call_response.status_code == 302
    assert call_response.headers["location"] == "tel:+375291730180"
    assert viber_response.status_code == 302
    assert viber_response.headers["location"] == (
        "viber://chat?number=%2B375291730180"
    )


async def test_contact_link_rejects_invalid_phone() -> None:
    with pytest.raises(HTTPException):
        await call("123")
