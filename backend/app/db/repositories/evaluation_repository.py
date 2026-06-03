from sqlalchemy import select

from app.db.models import EvaluationResult
from app.db.repositories.base import Repository


class EvaluationRepository(Repository):
    async def create(self, conversation_id: int, scores: dict, overall: float) -> EvaluationResult:
        evaluation = EvaluationResult(conversation_id=conversation_id, scores=scores, overall=overall)
        self.session.add(evaluation)
        await self.session.commit()
        await self.session.refresh(evaluation)
        return evaluation

    async def list_recent(self, limit: int = 50) -> list[EvaluationResult]:
        result = await self.session.execute(
            select(EvaluationResult).order_by(EvaluationResult.created_at.desc()).limit(limit)
        )
        return list(result.scalars().all())
