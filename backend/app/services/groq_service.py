from groq import Groq
from app.core.config import settings

_client: Groq | None = None

SYSTEM_PROMPT = "You are a helpful AI assistant. Be concise and clear."


def get_client() -> Groq:
    global _client
    if _client is None:
        _client = Groq(api_key=settings.groq_api_key)
    return _client


def apply_sliding_window(history: list[dict]) -> list[dict]:
    max_msgs = settings.max_history_messages
    if len(history) <= max_msgs:
        return history
    overflow = len(history) - max_msgs
    overflow += overflow % 2  # always remove full pairs
    return history[overflow:]


def chat(history: list[dict]) -> tuple[str, list[dict]]:
    windowed = apply_sliding_window(history)
    response = get_client().chat.completions.create(
        model=settings.groq_model,
        messages=[{"role": "system", "content": SYSTEM_PROMPT}] + windowed,
    )
    reply = response.choices[0].message.content
    return reply, windowed + [{"role": "assistant", "content": reply}]
