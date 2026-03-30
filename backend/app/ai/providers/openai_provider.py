from collections.abc import AsyncIterator

from openai import AsyncOpenAI

from app.ai.base import AIProvider


class OpenAIProvider(AIProvider):
    provider_name = "openai"

    def __init__(self, api_key: str) -> None:
        self._client = AsyncOpenAI(api_key=api_key)

    async def generate(
        self,
        prompt: str,
        context: list[dict],
        system_prompt: str,
    ) -> str:
        messages = [
            {"role": "system", "content": system_prompt},
            *context,
            {"role": "user", "content": prompt},
        ]

        response = await self._client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            max_tokens=4096,
        )
        return response.choices[0].message.content or ""

    async def stream(
        self,
        prompt: str,
        context: list[dict],
        system_prompt: str,
    ) -> AsyncIterator[str]:
        messages = [
            {"role": "system", "content": system_prompt},
            *context,
            {"role": "user", "content": prompt},
        ]

        stream = await self._client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            max_tokens=4096,
            stream=True,
        )

        async for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
