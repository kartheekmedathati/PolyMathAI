from abc import ABC, abstractmethod
from collections.abc import AsyncIterator


class AIProvider(ABC):
    provider_name: str

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        context: list[dict],
        system_prompt: str,
    ) -> str:
        """Generate a complete response."""
        ...

    @abstractmethod
    async def stream(
        self,
        prompt: str,
        context: list[dict],
        system_prompt: str,
    ) -> AsyncIterator[str]:
        """Stream response chunks."""
        ...
