from __future__ import annotations

from sqlalchemy import select

from src.backend.dao.base import BaseDAO
from src.db.models import SiteContacts


class SiteContactsDAO(BaseDAO[SiteContacts]):
    model = SiteContacts

    async def get_contacts(self, *, for_update: bool = False) -> SiteContacts | None:
        statement = select(SiteContacts).where(SiteContacts.id == 1)
        if for_update:
            statement = statement.with_for_update()
        return await self._session.scalar(statement)

    def update_field(
        self, contacts: SiteContacts, field: str, value: str
    ) -> SiteContacts:
        setattr(contacts, field, value)
        contacts.version += 1
        return contacts
