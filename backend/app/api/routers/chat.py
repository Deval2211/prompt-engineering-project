import asyncio
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.groq_service import chat

router = APIRouter()


class HistoryItem(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    history: list[HistoryItem] = []


class ChatResponse(BaseModel):
    reply: str
    history: list[HistoryItem]


@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(req: ChatRequest):
    if not req.message.strip():
        raise HTTPException(status_code=422, detail="Message cannot be empty")

    history = [h.model_dump() for h in req.history]
    history.append({"role": "user", "content": req.message.strip()})

    reply, updated_history = await asyncio.get_event_loop().run_in_executor(
        None, chat, history
    )
    return ChatResponse(reply=reply, history=[HistoryItem(**h) for h in updated_history])
