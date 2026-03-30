from app.ai.base import AIProvider


class ProviderRegistry:
    def __init__(self) -> None:
        self._providers: dict[str, AIProvider] = {}

    def register(self, provider: AIProvider) -> None:
        self._providers[provider.provider_name] = provider

    def get(self, name: str) -> AIProvider:
        provider = self._providers.get(name)
        if provider is None:
            raise ValueError(
                f"Provider '{name}' not available. "
                f"Available: {', '.join(self._providers.keys())}"
            )
        return provider

    def list_available(self) -> list[str]:
        return list(self._providers.keys())

    def has(self, name: str) -> bool:
        return name in self._providers


registry = ProviderRegistry()


def init_providers() -> None:
    from app.config import settings

    if settings.anthropic_api_key:
        from app.ai.providers.claude import ClaudeProvider
        registry.register(ClaudeProvider(settings.anthropic_api_key))

    if settings.openai_api_key:
        from app.ai.providers.openai_provider import OpenAIProvider
        registry.register(OpenAIProvider(settings.openai_api_key))

    if settings.gemini_api_key:
        from app.ai.providers.gemini import GeminiProvider
        registry.register(GeminiProvider(settings.gemini_api_key))

    if settings.groq_api_key:
        from app.ai.providers.groq_provider import GroqProvider
        registry.register(GroqProvider(settings.groq_api_key))

    from app.ai.providers.mock import MockProvider
    registry.register(MockProvider())
