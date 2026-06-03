from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_session
from app.db.repositories.evaluation_repository import EvaluationRepository
from app.schemas.evaluation import EvaluationResultOut, EvaluationRunRequest, EvaluationScore
from app.services.evaluation import EvaluationService
from app.services.ollama import OllamaClient

router = APIRouter(prefix="/evaluations", tags=["evaluations"])


@router.get("", response_model=list[EvaluationResultOut])
async def list_evaluations(session: AsyncSession = Depends(get_session)) -> list[EvaluationResultOut]:
    repo = EvaluationRepository(session)
    results = await repo.list_recent()
    return results


@router.post("/run", response_model=EvaluationScore)
async def run_evaluation(payload: EvaluationRunRequest) -> EvaluationScore:
    evaluator = EvaluationService(OllamaClient())
    return await evaluator.evaluate(payload.user_message, payload.assistant_message)
