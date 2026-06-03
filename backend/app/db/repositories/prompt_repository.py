from sqlalchemy import select

from app.db.models import PromptSettings
from app.db.repositories.base import Repository


class PromptRepository(Repository):
    async def get_current(self) -> PromptSettings | None:
        result = await self.session.execute(
            select(PromptSettings).order_by(PromptSettings.id.desc()).limit(1)
        )
        return result.scalars().first()

    async def upsert(self, payload: dict) -> PromptSettings:
        current = await self.get_current()
        if current is None:
            current = PromptSettings(**payload)
            self.session.add(current)
        else:
            for key, value in payload.items():
                setattr(current, key, value)

        await self.session.commit()
        await self.session.refresh(current)
        return current
