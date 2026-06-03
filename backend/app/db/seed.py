import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import FewShotExample, PromptSettings

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


async def seed_defaults(session: AsyncSession) -> None:
    prompt_exists = await session.scalar(select(PromptSettings.id))
    if not prompt_exists:
        payload = json.loads((DATA_DIR / "default_prompt_settings.json").read_text(encoding="utf-8"))
        session.add(PromptSettings(**payload))

    examples_exist = await session.scalar(select(FewShotExample.id))
    if not examples_exist:
        payload = json.loads((DATA_DIR / "few_shots.json").read_text(encoding="utf-8"))
        session.add_all([FewShotExample(**example) for example in payload.get("examples", [])])

    await session.commit()
