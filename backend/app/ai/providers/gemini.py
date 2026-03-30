import asyncio
import json
from collections.abc import AsyncIterator

import httpx

from app.ai.base import AIProvider

# Models to try in order (fallback chain)
MODELS = [
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
]


class GeminiProvider(AIProvider):
    """Google Gemini provider using the REST API (free tier: 15 req/min, 1M tokens/day)."""

    provider_name = "gemini"

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key
        self._base_url = "https://generativelanguage.googleapis.com/v1beta"

    def _build_contents(self, prompt: str, context: list[dict], system_prompt: str) -> tuple[list[dict], dict]:
        contents = []
        for msg in context:
            role = "model" if msg["role"] == "assistant" else "user"
            contents.append({"role": role, "parts": [{"text": msg["content"]}]})
        contents.append({"role": "user", "parts": [{"text": prompt}]})

        system_instruction = {"parts": [{"text": system_prompt}]}
        return contents, system_instruction

    async def generate(
        self,
        prompt: str,
        context: list[dict],
        system_prompt: str,
    ) -> str:
        contents, system_instruction = self._build_contents(prompt, context, system_prompt)

        payload = {
            "contents": contents,
            "systemInstruction": system_instruction,
            "generationConfig": {"maxOutputTokens": 4096},
        }

        async with httpx.AsyncClient(timeout=120.0) as client:
            # Try each model with retry
            last_error = None
            for model in MODELS:
                for attempt in range(3):
                    url = f"{self._base_url}/models/{model}:generateContent"
                    try:
                        response = await client.post(
                            url,
                            json=payload,
                            params={"key": self._api_key},
                        )
                        if response.status_code == 429:
                            wait = 2 ** attempt
                            last_error = f"Rate limited on {model}, retrying in {wait}s..."
                            await asyncio.sleep(wait)
                            continue
                        response.raise_for_status()
                        data = response.json()

                        candidates = data.get("candidates", [])
                        if not candidates:
                            return "No response generated."

                        parts = candidates[0].get("content", {}).get("parts", [])
                        return "".join(part.get("text", "") for part in parts)

                    except httpx.HTTPStatusError as e:
                        last_error = str(e)
                        if e.response.status_code == 429:
                            await asyncio.sleep(2 ** attempt)
                            continue
                        break  # Try next model for non-429 errors

            raise ValueError(f"All Gemini models failed. Last error: {last_error}")

    async def stream(
        self,
        prompt: str,
        context: list[dict],
        system_prompt: str,
    ) -> AsyncIterator[str]:
        contents, system_instruction = self._build_contents(prompt, context, system_prompt)

        payload = {
            "contents": contents,
            "systemInstruction": system_instruction,
            "generationConfig": {"maxOutputTokens": 4096},
        }

        model = MODELS[0]
        url = f"{self._base_url}/models/{model}:streamGenerateContent"

        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream(
                "POST",
                url,
                json=payload,
                params={"key": self._api_key, "alt": "sse"},
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        chunk = json.loads(line[6:])
                        candidates = chunk.get("candidates", [])
                        if candidates:
                            parts = candidates[0].get("content", {}).get("parts", [])
                            for part in parts:
                                text = part.get("text", "")
                                if text:
                                    yield text
