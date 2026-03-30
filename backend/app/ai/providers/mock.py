import asyncio
from collections.abc import AsyncIterator

from app.ai.base import AIProvider


class MockProvider(AIProvider):
    provider_name = "mock"

    async def generate(
        self,
        prompt: str,
        context: list[dict],
        system_prompt: str,
    ) -> str:
        return (
            f"**Mock AI Response**\n\n"
            f"You asked: *{prompt}*\n\n"
            f"This is a mock response for testing. In production, this would be "
            f"replaced by a real AI provider (Claude or OpenAI).\n\n"
            f"Context included {len(context)} previous messages."
        )

    async def stream(
        self,
        prompt: str,
        context: list[dict],
        system_prompt: str,
    ) -> AsyncIterator[str]:
        response = await self.generate(prompt, context, system_prompt)
        words = response.split(" ")
        for word in words:
            yield word + " "
            await asyncio.sleep(0.05)
