from collections.abc import AsyncGenerator

from app.core.config import settings
from app.db.repositories.conversation_repository import ConversationRepository
from app.db.repositories.evaluation_repository import EvaluationRepository
from app.db.repositories.example_repository import ExampleRepository
from app.db.repositories.prompt_repository import PromptRepository
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.evaluation import EvaluationService
from app.services.ollama import OllamaClient
from app.services.prompt_engine import build_messages


class ChatService:
    def __init__(self, session) -> None:
        self.session = session
        self.prompt_repo = PromptRepository(session)
        self.example_repo = ExampleRepository(session)
        self.conversation_repo = ConversationRepository(session)
        self.evaluation_repo = EvaluationRepository(session)
        self.ollama = OllamaClient()
        self.evaluator = EvaluationService(self.ollama)

    async def run_chat(self, request: ChatRequest) -> ChatResponse:
        prompt_settings = await self.prompt_repo.get_current()
        if prompt_settings is None:
            raise ValueError("Prompt settings are missing.")

        conversation_id = request.conversation_id
        if conversation_id is None:
            title = self._derive_title(request.message)
            conversation = await self.conversation_repo.create(title)
            conversation_id = conversation.id

        history = await self.conversation_repo.get_messages(conversation_id, settings.max_history_messages)
        await self.conversation_repo.add_message(conversation_id, "user", request.message)

        few_shots = await self.example_repo.list()
        messages = build_messages(prompt_settings, few_shots, history, request.message)

        assistant_text = await self.ollama.chat(messages)
        evaluation = await self.evaluator.evaluate(request.message, assistant_text)

        await self.conversation_repo.add_message(
            conversation_id,
            "assistant",
            assistant_text,
            evaluation_score=evaluation.overall,
            evaluation_breakdown=evaluation.model_dump(),
        )
        await self.evaluation_repo.create(conversation_id, evaluation.model_dump(), evaluation.overall)

        return ChatResponse(
            conversation_id=conversation_id,
            response=assistant_text,
            evaluation=evaluation,
        )

    async def stream_chat(self, request: ChatRequest) -> AsyncGenerator[dict, None]:
        prompt_settings = await self.prompt_repo.get_current()
        if prompt_settings is None:
            raise ValueError("Prompt settings are missing.")

        conversation_id = request.conversation_id
        if conversation_id is None:
            title = self._derive_title(request.message)
            conversation = await self.conversation_repo.create(title)
            conversation_id = conversation.id

        history = await self.conversation_repo.get_messages(conversation_id, settings.max_history_messages)
        await self.conversation_repo.add_message(conversation_id, "user", request.message)

        few_shots = await self.example_repo.list()
        messages = build_messages(prompt_settings, few_shots, history, request.message)

        yield {"type": "meta", "conversation_id": conversation_id}

        assistant_text = ""
        async for token in self.ollama.stream_chat(messages):
            assistant_text += token
            yield {"type": "token", "value": token}

        evaluation = await self.evaluator.evaluate(request.message, assistant_text)
        await self.conversation_repo.add_message(
            conversation_id,
            "assistant",
            assistant_text,
            evaluation_score=evaluation.overall,
            evaluation_breakdown=evaluation.model_dump(),
        )
        await self.evaluation_repo.create(conversation_id, evaluation.model_dump(), evaluation.overall)

        yield {"type": "done", "evaluation": evaluation.model_dump()}

    @staticmethod
    def _derive_title(message: str) -> str:
        words = message.strip().split()
        title = " ".join(words[:6]) if words else "Luxury Travel Inquiry"
        return title[:120]
