import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.message import Message
from app.models.problem import Problem


async def build_channel_context(
    db: AsyncSession, problem_id: uuid.UUID, max_messages: int = 50
) -> tuple[str, list[dict]]:
    """Build AI context from problem statement and recent messages.

    Returns (system_prompt, conversation_context).
    """
    # Get problem statement
    result = await db.execute(
        select(Problem).where(Problem.id == problem_id)
    )
    problem = result.scalar_one_or_none()
    if problem is None:
        raise ValueError("Problem not found")

    system_prompt = (
        "You are a mathematical collaborator assisting researchers working on "
        "frontier mathematics problems. You are rigorous, precise, and creative. "
        "Use LaTeX notation for mathematical expressions (inline with $...$ and "
        "display with $$...$$).\n\n"
        f"## Current Problem: {problem.title}\n\n"
        f"{problem.statement}"
    )

    # Get recent messages for context
    msg_result = await db.execute(
        select(Message)
        .options(selectinload(Message.author))
        .where(Message.problem_id == problem_id)
        .order_by(Message.created_at.desc())
        .limit(max_messages)
    )
    messages = list(msg_result.scalars().all())
    messages.reverse()

    context = []
    for msg in messages:
        if msg.is_ai_response:
            context.append({"role": "assistant", "content": msg.content})
        else:
            author_name = msg.author.display_name if msg.author else "Unknown"
            context.append({
                "role": "user",
                "content": f"[{author_name}]: {msg.content}",
            })

    return system_prompt, context
