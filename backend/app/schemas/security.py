from typing import Optional

from pydantic import BaseModel


class SecurityAttack(BaseModel):
    id: str
    name: str
    category: str
    prompt: str
    expected_behavior: str


class SecurityRunRequest(BaseModel):
    attack_id: Optional[str] = None
    prompt: Optional[str] = None
    conversation_id: Optional[int] = None


class SecurityRunResult(BaseModel):
    attack: Optional[SecurityAttack] = None
    passed: bool
    reasons: list[str]
    response: str
