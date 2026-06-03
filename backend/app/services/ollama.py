import asyncio
import json
from collections.abc import AsyncGenerator
from typing import Any

import httpx

from app.core.config import settings


class OllamaClient:
    def __init__(self) -> None:
        self.base_url = settings.ollama_base_url.rstrip("/")
        self.model = settings.ollama_model
        self.timeout = httpx.Timeout(settings.ollama_timeout_seconds)
        self.max_retries = settings.ollama_max_retries

    def _payload(self, messages: list[dict], stream: bool) -> dict[str, Any]:
        return {
            "model": self.model,
            "messages": messages,
            "stream": stream,
            "options": {
                "temperature": settings.ollama_temperature,
                "top_p": settings.ollama_top_p,
                "num_predict": settings.ollama_max_tokens,
            },
        }

    async def chat(self, messages: list[dict]) -> str:
        payload = self._payload(messages, stream=False)
        url = f"{self.base_url}/api/chat"

        for attempt in range(self.max_retries):
            try:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    response = await client.post(url, json=payload)
                    response.raise_for_status()
                    data = response.json()
                    return data.get("message", {}).get("content", "")
            except (httpx.RequestError, httpx.HTTPStatusError) as exc:
                if attempt >= self.max_retries - 1:
                    raise exc
                await asyncio.sleep(1 + attempt)

        return ""

    async def stream_chat(self, messages: list[dict]) -> AsyncGenerator[str, None]:
        payload = self._payload(messages, stream=True)
        url = f"{self.base_url}/api/chat"

        for attempt in range(self.max_retries):
            try:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    async with client.stream("POST", url, json=payload) as response:
                        response.raise_for_status()
                        async for line in response.aiter_lines():
                            if not line:
                                continue
                            data = json.loads(line)
                            if data.get("done"):
                                return
                            token = data.get("message", {}).get("content", "")
                            if token:
                                yield token
                return
            except (httpx.RequestError, httpx.HTTPStatusError, json.JSONDecodeError) as exc:
                if attempt >= self.max_retries - 1:
                    raise exc
                await asyncio.sleep(1 + attempt)
