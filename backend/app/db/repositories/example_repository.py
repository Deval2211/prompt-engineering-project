from sqlalchemy import select

from app.db.models import FewShotExample
from app.db.repositories.base import Repository


class ExampleRepository(Repository):
    async def list(self, category: str | None = None) -> list[FewShotExample]:
        statement = select(FewShotExample)
        if category:
            statement = statement.where(FewShotExample.category == category)
        statement = statement.order_by(FewShotExample.updated_at.desc())
        result = await self.session.execute(statement)
        return list(result.scalars().all())

    async def get(self, example_id: int) -> FewShotExample | None:
        result = await self.session.execute(select(FewShotExample).where(FewShotExample.id == example_id))
        return result.scalars().first()

    async def create(self, payload: dict) -> FewShotExample:
        example = FewShotExample(**payload)
        self.session.add(example)
        await self.session.commit()
        await self.session.refresh(example)
        return example

    async def update(self, example: FewShotExample, payload: dict) -> FewShotExample:
        for key, value in payload.items():
            if value is not None:
                setattr(example, key, value)
        await self.session.commit()
        await self.session.refresh(example)
        return example

    async def delete(self, example: FewShotExample) -> None:
        await self.session.delete(example)
        await self.session.commit()
