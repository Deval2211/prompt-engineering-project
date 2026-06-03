from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.db.models import Conversation, Message
from app.db.repositories.base import Repository


class ConversationRepository(Repository):
    async def list(self, limit: int = 50) -> list[Conversation]:
        result = await self.session.execute(
            select(Conversation).order_by(Conversation.created_at.desc()).limit(limit)
        )
        return list(result.scalars().all())

    async def get(self, conversation_id: int) -> Conversation | None:
        result = await self.session.execute(
            select(Conversation)
            .where(Conversation.id == conversation_id)
            .options(selectinload(Conversation.messages))
        )
        return result.scalars().first()

    async def create(self, title: str) -> Conversation:
        conversation = Conversation(title=title)
        self.session.add(conversation)
        await self.session.commit()
        await self.session.refresh(conversation)
        return conversation

    async def add_message(
        self,
        conversation_id: int,
        role: str,
        content: str,
        evaluation_score: float | None = None,
        evaluation_breakdown: dict | None = None,
    ) -> Message:
        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            evaluation_score=evaluation_score,
            evaluation_breakdown=evaluation_breakdown,
        )
        self.session.add(message)
        await self.session.commit()
        await self.session.refresh(message)
        return message

    async def get_messages(self, conversation_id: int, limit: int = 20) -> list[Message]:
        result = await self.session.execute(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.asc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def delete(self, conversation_id: int) -> None:
        conversation = await self.get(conversation_id)
        if conversation:
            await self.session.delete(conversation)
            await self.session.commit()

    
        result = await self.session.execute(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.desc())
            .limit(1)
        )
        return result.scalars().first()
