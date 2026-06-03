import json

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_session
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat import ChatService

router = APIRouter(tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, session: AsyncSession = Depends(get_session)) -> ChatResponse:
    service = ChatService(session)
    return await service.run_chat(request)


@router.post("/chat/stream")
async def chat_stream(request: ChatRequest, session: AsyncSession = Depends(get_session)) -> StreamingResponse:
    service = ChatService(session)

    async def event_stream():
        async for payload in service.stream_chat(request):
            yield json.dumps(payload) + "\n"

    return StreamingResponse(event_stream(), media_type="application/x-ndjson")
