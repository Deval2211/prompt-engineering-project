from typing import Optional

from pydantic import BaseModel, Field

from app.schemas.evaluation import EvaluationScore


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)
    conversation_id: Optional[int] = None


class ChatResponse(BaseModel):
    conversation_id: int
    response: str
    evaluation: Optional[EvaluationScore] = None
