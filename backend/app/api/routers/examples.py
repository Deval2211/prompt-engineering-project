from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_session
from app.db.repositories.example_repository import ExampleRepository
from app.schemas.example import FewShotExampleCreate, FewShotExampleOut, FewShotExampleUpdate

router = APIRouter(prefix="/examples", tags=["examples"])


@router.get("", response_model=list[FewShotExampleOut])
async def list_examples(
    category: str | None = None,
    session: AsyncSession = Depends(get_session),
) -> list[FewShotExampleOut]:
    repo = ExampleRepository(session)
    return await repo.list(category)


@router.post("", response_model=FewShotExampleOut)
async def create_example(
    payload: FewShotExampleCreate,
    session: AsyncSession = Depends(get_session),
) -> FewShotExampleOut:
    repo = ExampleRepository(session)
    return await repo.create(payload.model_dump())


@router.put("/{example_id}", response_model=FewShotExampleOut)
async def update_example(
    example_id: int,
    payload: FewShotExampleUpdate,
    session: AsyncSession = Depends(get_session),
) -> FewShotExampleOut:
    repo = ExampleRepository(session)
    existing = await repo.get(example_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Example not found")
    return await repo.update(existing, payload.model_dump(exclude_unset=True))


@router.delete("/{example_id}")
async def delete_example(
    example_id: int,
    session: AsyncSession = Depends(get_session),
) -> dict:
    repo = ExampleRepository(session)
    existing = await repo.get(example_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Example not found")
    await repo.delete(existing)
    return {"status": "deleted"}
