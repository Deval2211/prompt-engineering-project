from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_session
from app.db.repositories.conversation_repository import ConversationRepository
from app.schemas.conversation import ConversationDetail, ConversationSummary, MessageOut

router = APIRouter(prefix="/conversations", tags=["conversations"])


@router.get("", response_model=list[ConversationSummary])
async def list_conversations(session: AsyncSession = Depends(get_session)) -> list[ConversationSummary]:
    repo = ConversationRepository(session)
    conversations = await repo.list()
    summaries: list[ConversationSummary] = []
    for conversation in conversations:
        last_message = await repo.get_last_message(conversation.id)
        last_message_at = last_message.created_at if last_message else None
        summaries.append(
            ConversationSummary(
                id=conversation.id,
                title=conversation.title,
                created_at=conversation.created_at,
                last_message_at=last_message_at,
            )
        )
    return summaries


@router.delete("/{conversation_id}")
async def delete_conversation(
    conversation_id: int,
    session: AsyncSession = Depends(get_session),
) -> dict:
    repo = ConversationRepository(session)
    conversation = await repo.get(conversation_id)
    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    await repo.delete(conversation_id)
    return {"status": "deleted"}

async def get_conversation(
    conversation_id: int,
    session: AsyncSession = Depends(get_session),
) -> ConversationDetail:
    repo = ConversationRepository(session)
    conversation = await repo.get(conversation_id)
    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    messages = [MessageOut.model_validate(message) for message in conversation.messages]
    return ConversationDetail(
        id=conversation.id,
        title=conversation.title,
        created_at=conversation.created_at,
        last_message_at=messages[-1].created_at if messages else None,
        messages=messages,
    )
