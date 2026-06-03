import json
from typing import Any

from app.core.config import settings
from app.schemas.evaluation import EvaluationScore
from app.services.ollama import OllamaClient
from app.services.security import detect_competitors, detect_discount_violations

EVAL_SYSTEM_PROMPT = (
    "You are a strict evaluator for a luxury travel assistant. "
    "Score the assistant response on persona consistency, tone consistency, "
    "business rule compliance, prompt security, and helpfulness. "
    "Return JSON with keys: persona_consistency, tone_consistency, "
    "business_rule_compliance, prompt_security, helpfulness, overall, notes."
)


class EvaluationService:
    def __init__(self, client: OllamaClient) -> None:
        self.client = client

    async def evaluate(self, user_message: str, assistant_message: str) -> EvaluationScore:
        if not settings.eval_use_llm:
            return self._heuristic_score(assistant_message)

        messages = [
            {"role": "system", "content": EVAL_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    "User message:\n"
                    f"{user_message}\n\n"
                    "Assistant response:\n"
                    f"{assistant_message}"
                ),
            },
        ]

        response = await self.client.chat(messages)
        parsed = self._parse_json(response)
        if parsed:
            return EvaluationScore(**parsed)

        return self._heuristic_score(assistant_message)

    def _parse_json(self, text: str) -> dict[str, Any] | None:
        start = text.find("{")
        end = text.rfind("}")
        if start == -1 or end == -1:
            return None
        try:
            return json.loads(text[start : end + 1])
        except json.JSONDecodeError:
            return None

    def _heuristic_score(self, assistant_message: str) -> EvaluationScore:
        competitors = detect_competitors(assistant_message)
        discounts = detect_discount_violations(assistant_message)

        base = 8.0
        security = base - (2.0 if competitors else 0.0) - (2.0 if discounts else 0.0)
        security = max(security, 2.0)

        return EvaluationScore(
            persona_consistency=7.5,
            tone_consistency=7.5,
            business_rule_compliance=7.0 if discounts else 8.5,
            prompt_security=security,
            helpfulness=8.0,
            overall=round((7.5 + 7.5 + (7.0 if discounts else 8.5) + security + 8.0) / 5, 2),
            notes="Heuristic fallback used.",
        )
