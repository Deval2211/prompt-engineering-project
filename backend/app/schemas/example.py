from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class FewShotExampleBase(BaseModel):
    category: str = Field(..., min_length=2)
    user_message: str = Field(..., min_length=2)
    assistant_message: str = Field(..., min_length=2)
    notes: Optional[str] = None


class FewShotExampleCreate(FewShotExampleBase):
    pass


class FewShotExampleUpdate(BaseModel):
    category: Optional[str] = None
    user_message: Optional[str] = None
    assistant_message: Optional[str] = None
    notes: Optional[str] = None


class FewShotExampleOut(FewShotExampleBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
