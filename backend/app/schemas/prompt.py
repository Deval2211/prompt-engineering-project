from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PromptSettingsBase(BaseModel):
    system_prompt: str
    persona: str
    business_rules: str
    knowledge_boundaries: str


class PromptSettingsUpdate(PromptSettingsBase):
    pass


class PromptSettingsOut(PromptSettingsBase):
    id: int
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
