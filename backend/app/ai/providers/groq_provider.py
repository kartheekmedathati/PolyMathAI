from collections.abc import AsyncIterator

import httpx

from app.ai.base import AIProvider


class GroqProvider(AIProvider):
    """Groq provider using OpenAI-compatible REST API (free tier available)."""

    provider_name = "groq"

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key
        self._model = "llama-3.3-70b-versatile"
        self._base_url = "https://api.groq.com/openai/v1"

    def _build_messages(self, prompt: str, context: list[dict], system_prompt: str) -> list[dict]:
        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(context)
        messages.append({"role": "user", "content": prompt})
        return messages

    async def generate(
        self,
        prompt: str,
        context: list[dict],
        system_prompt: str,
    ) -> str:
        messages = self._build_messages(prompt, context, system_prompt)

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{self._base_url}/chat/completions",
                json={
                    "model": self._model,
                    "messages": messages,
                    "max_tokens": 4096,
                },
                headers={
                    "Authorization": f"Bearer {self._api_key}",
                    "Content-Type": "application/json",
                },
            )
            response.raise_for_status()
            data = response.json()

        return data["choices"][0]["message"]["content"]

    async def stream(
        self,
        prompt: str,
        context: list[dict],
        system_prompt: str,
    ) -> AsyncIterator[str]:
        messages = self._build_messages(prompt, context, system_prompt)

        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream(
                "POST",
                f"{self._base_url}/chat/completions",
                json={
                    "model": self._model,
                    "messages": messages,
                    "max_tokens": 4096,
                    "stream": True,
                },
                headers={
                    "Authorization": f"Bearer {self._api_key}",
                    "Content-Type": "application/json",
                },
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line.startswith("data: ") and line.strip() != "data: [DONE]":
                        import json
                        chunk = json.loads(line[6:])
                        delta = chunk["choices"][0].get("delta", {})
                        content = delta.get("content", "")
                        if content:
                            yield content
