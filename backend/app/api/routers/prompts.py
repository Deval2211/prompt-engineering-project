from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_session
from app.db.repositories.prompt_repository import PromptRepository
from app.schemas.prompt import PromptSettingsOut, PromptSettingsUpdate

router = APIRouter(prefix="/prompts", tags=["prompts"])


@router.get("", response_model=PromptSettingsOut)
async def get_prompts(session: AsyncSession = Depends(get_session)) -> PromptSettingsOut:
    repo = PromptRepository(session)
    settings = await repo.get_current()
    if settings is None:
        raise HTTPException(status_code=404, detail="Prompt settings not found")
    return settings


@router.put("", response_model=PromptSettingsOut)
async def update_prompts(
    payload: PromptSettingsUpdate,
    session: AsyncSession = Depends(get_session),
) -> PromptSettingsOut:
    repo = PromptRepository(session)
    return await repo.upsert(payload.model_dump())
