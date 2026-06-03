from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class MessageOut(BaseModel):
    id: int
    role: str
    content: str
    evaluation_score: Optional[float] = None
    evaluation_breakdown: Optional[dict] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ConversationSummary(BaseModel):
    id: int
    title: str
    created_at: datetime
    last_message_at: Optional[datetime] = None


class ConversationDetail(ConversationSummary):
    messages: list[MessageOut]
