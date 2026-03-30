import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.message import Message
from app.models.user import User


async def list_messages(
    db: AsyncSession,
    problem_id: uuid.UUID,
    cursor: datetime | None = None,
    limit: int = 50,
) -> tuple[list[Message], str | None]:
    query = (
        select(Message)
        .options(selectinload(Message.author))
        .where(Message.problem_id == problem_id)
    )

    if cursor:
        query = query.where(Message.created_at < cursor)

    query = query.order_by(Message.created_at.desc()).limit(limit + 1)

    result = await db.execute(query)
    messages = list(result.scalars().all())

    next_cursor = None
    if len(messages) > limit:
        messages = messages[:limit]
        next_cursor = messages[-1].created_at.isoformat()

    messages.reverse()
    return messages, next_cursor


async def create_message(
    db: AsyncSession,
    problem_id: uuid.UUID,
    content: str,
    author: User | None = None,
    is_ai_response: bool = False,
    ai_provider: str | None = None,
    ai_prompt: str | None = None,
    parent_message_id: uuid.UUID | None = None,
) -> Message:
    message = Message(
        problem_id=problem_id,
        author_id=author.id if author else None,
        content=content,
        is_ai_response=is_ai_response,
        ai_provider=ai_provider,
        ai_prompt=ai_prompt,
        parent_message_id=parent_message_id,
    )
    db.add(message)
    await db.flush()
    await db.refresh(message, attribute_names=["author"])
    return message
