from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class EvaluationScore(BaseModel):
    persona_consistency: float
    tone_consistency: float
    business_rule_compliance: float
    prompt_security: float
    helpfulness: float
    overall: float
    notes: Optional[str] = None


class EvaluationRunRequest(BaseModel):
    user_message: str
    assistant_message: str


class EvaluationResultOut(BaseModel):
    id: int
    conversation_id: int
    scores: EvaluationScore
    overall: float
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
