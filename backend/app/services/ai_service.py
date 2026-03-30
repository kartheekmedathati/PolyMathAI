import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.context import build_channel_context
from app.ai.registry import registry
from app.models.message import Message
from app.models.user import User
from app.services.message_service import create_message


async def prompt_in_channel(
    db: AsyncSession,
    problem_id: uuid.UUID,
    user: User,
    prompt: str,
    provider_name: str = "claude",
) -> Message:
    """Send an AI prompt in a channel and save both prompt and response as messages."""
    # Save the user's prompt as a message
    await create_message(db, problem_id, prompt, author=user)

    # Build context and generate response
    system_prompt, context = await build_channel_context(db, problem_id)
    provider = registry.get(provider_name)
    response_text = await provider.generate(prompt, context, system_prompt)

    # Save AI response as a message
    ai_message = await create_message(
        db,
        problem_id,
        response_text,
        is_ai_response=True,
        ai_provider=provider_name,
        ai_prompt=prompt,
    )

    return ai_message
