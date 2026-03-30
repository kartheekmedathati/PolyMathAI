from pydantic import BaseModel


class AIPromptRequest(BaseModel):
    prompt: str
    provider: str = "claude"


class AIProviderInfo(BaseModel):
    name: str
    available: bool
