from collections.abc import AsyncIterator

import anthropic

from app.ai.base import AIProvider


class ClaudeProvider(AIProvider):
    provider_name = "claude"

    def __init__(self, api_key: str) -> None:
        self._client = anthropic.AsyncAnthropic(api_key=api_key)

    async def generate(
        self,
        prompt: str,
        context: list[dict],
        system_prompt: str,
    ) -> str:
        messages = [*context, {"role": "user", "content": prompt}]

        response = await self._client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=4096,
            system=system_prompt,
            messages=messages,
        )
        return response.content[0].text

    async def stream(
        self,
        prompt: str,
        context: list[dict],
        system_prompt: str,
    ) -> AsyncIterator[str]:
        messages = [*context, {"role": "user", "content": prompt}]

        async with self._client.messages.stream(
            model="claude-sonnet-4-6",
            max_tokens=4096,
            system=system_prompt,
            messages=messages,
        ) as stream:
            async for text in stream.text_stream:
                yield text
