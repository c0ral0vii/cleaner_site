from __future__ import annotations

from sqlalchemy import select

from src.backend.dao.base import BaseDAO
from src.db.models import CalculatorSettings


class CalculatorSettingsDAO(BaseDAO[CalculatorSettings]):
    model = CalculatorSettings

    async def get_settings(
        self, *, for_update: bool = False
    ) -> CalculatorSettings | None:
        statement = select(CalculatorSettings).where(CalculatorSettings.id == 1)
        if for_update:
            statement = statement.with_for_update()
        return await self._session.scalar(statement)

    def update_config(
        self, settings: CalculatorSettings, config: dict
    ) -> CalculatorSettings:
        settings.config = config
        settings.version += 1
        return settings
