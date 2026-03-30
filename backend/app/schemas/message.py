import uuid
from datetime import datetime

from pydantic import BaseModel

from app.schemas.user import UserResponse


class MessageCreate(BaseModel):
    content: str
    parent_message_id: uuid.UUID | None = None


class MessageResponse(BaseModel):
    id: uuid.UUID
    problem_id: uuid.UUID
    author_id: uuid.UUID | None
    author: UserResponse | None = None
    content: str
    is_ai_response: bool
    ai_provider: str | None
    ai_prompt: str | None
    parent_message_id: uuid.UUID | None
    created_at: datetime

    model_config = {"from_attributes": True}


class MessageListResponse(BaseModel):
    items: list[MessageResponse]
    next_cursor: str | None
