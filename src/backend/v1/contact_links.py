from __future__ import annotations

import re
from urllib.parse import quote

from fastapi import APIRouter, HTTPException
from fastapi.responses import RedirectResponse

router = APIRouter(prefix="/contact-links", tags=["contact-links"])


def _phone(raw_phone: str) -> str:
    digits = re.sub(r"\D", "", raw_phone)
    if len(digits) != 12 or not digits.startswith("375"):
        raise HTTPException(status_code=404, detail="Некорректный номер телефона")
    return f"+{digits}"


@router.get("/call/{phone}", include_in_schema=False)
async def call(phone: str) -> RedirectResponse:
    return RedirectResponse(f"tel:{_phone(phone)}", status_code=302)


@router.get("/viber/{phone}", include_in_schema=False)
async def viber(phone: str) -> RedirectResponse:
    target = f"viber://chat?number={quote(_phone(phone), safe='')}"
    return RedirectResponse(target, status_code=302)
