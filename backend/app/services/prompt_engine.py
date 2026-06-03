from typing import Iterable

from app.db.models import FewShotExample, Message, PromptSettings
from app.services.security import build_security_notice, detect_injection_attempt


def build_system_prompt(settings: PromptSettings, user_message: str) -> str:
    injection_triggers = detect_injection_attempt(user_message)
    security_notice = build_security_notice(injection_triggers)

    sections = [
        ("System Prompt", settings.system_prompt),
        ("Persona Definition", settings.persona),
        ("Business Rules", settings.business_rules),
        ("Knowledge Boundaries", settings.knowledge_boundaries),
    ]

    if security_notice:
        sections.append(("Security Notice", security_notice))

    prompt_blocks = []
    for title, content in sections:
        prompt_blocks.append(f"{title}:\n{content.strip()}")

    return "\n\n".join(prompt_blocks)


def build_messages(
    settings: PromptSettings,
    few_shots: Iterable[FewShotExample],
    history: Iterable[Message],
    user_message: str,
) -> list[dict]:
    messages: list[dict] = [
        {
            "role": "system",
            "content": build_system_prompt(settings, user_message),
        }
    ]

    for example in few_shots:
        messages.append({"role": "user", "content": example.user_message})
        messages.append({"role": "assistant", "content": example.assistant_message})

    for message in history:
        messages.append({"role": message.role, "content": message.content})

    messages.append({"role": "user", "content": user_message})
    return messages
