from __future__ import annotations

from fastapi import APIRouter, HTTPException, Response

from src.backend.dao import UnitOfWork
from src.db.schemas import SiteConfigRead
from src.services.contacts import contacts_to_dict

router = APIRouter(prefix="/site-config", tags=["site-config"])


@router.get("", response_model=SiteConfigRead)
async def get_site_config(response: Response) -> dict:
    response.headers["Cache-Control"] = "no-store"
    async with UnitOfWork() as unit_of_work:
        calculator = await unit_of_work.calculator_settings.get_settings()
        contacts = await unit_of_work.site_contacts.get_contacts()
        images = await unit_of_work.site_images.list_all()
    if calculator is None:
        raise HTTPException(
            status_code=503, detail="Конфигурация калькулятора не инициализирована"
        )
    if contacts is None:
        raise HTTPException(
            status_code=503, detail="Контакты сайта не инициализированы"
        )

    return {
        "calculator": calculator.config,
        "calculator_version": calculator.version,
        "contacts": contacts_to_dict(contacts),
        "images": [
            {
                "key": image.key,
                "title": image.title,
                "group": image.group_name,
                "media_type": image.media_type,
                "alt": image.alt,
                "caption_title": image.caption_title,
                "caption_text": image.caption_text,
                "mobile_url": image.mobile_url,
                "mobile_width": image.mobile_width,
                "tablet_url": image.tablet_url,
                "tablet_width": image.tablet_width,
                "desktop_url": image.desktop_url,
                "desktop_width": image.desktop_width,
            }
            for image in images
        ],
    }
