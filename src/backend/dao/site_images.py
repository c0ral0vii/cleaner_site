from __future__ import annotations

from sqlalchemy import select

from src.backend.dao.base import BaseDAO
from src.db.models import SiteImage


class SiteImageDAO(BaseDAO[SiteImage]):
    model = SiteImage

    async def list_all(self) -> list[SiteImage]:
        result = await self._session.scalars(
            select(SiteImage).order_by(SiteImage.sort_order, SiteImage.id)
        )
        return list(result.all())

    async def list_by_group(self, group_name: str) -> list[SiteImage]:
        result = await self._session.scalars(
            select(SiteImage)
            .where(SiteImage.group_name == group_name)
            .order_by(SiteImage.sort_order, SiteImage.id)
        )
        return list(result.all())

    def update_variants(
        self, image: SiteImage, variants: dict[str, str]
    ) -> SiteImage:
        image.mobile_url = variants["mobile"]
        image.mobile_width = 480
        image.tablet_url = variants["tablet"]
        image.tablet_width = 768
        image.desktop_url = variants["desktop"]
        image.desktop_width = 1200
        return image
