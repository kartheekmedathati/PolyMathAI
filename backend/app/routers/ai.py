import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.registry import registry
from app.database import get_db
from app.dependencies import require_approved
from app.models.user import User
from app.schemas.ai import AIPromptRequest, AIProviderInfo
from app.schemas.message import MessageResponse
from app.services import ai_service, problem_service

router = APIRouter(prefix="/api", tags=["ai"])


@router.post(
    "/problems/{problem_id}/ai-prompt",
    response_model=MessageResponse,
    status_code=201,
)
async def prompt_ai(
    problem_id: uuid.UUID,
    data: AIPromptRequest,
    user: Annotated[User, Depends(require_approved)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    problem = await problem_service.get_problem(db, problem_id)
    if problem is None:
        raise HTTPException(status_code=404, detail="Problem not found")

    try:
        ai_message = await ai_service.prompt_in_channel(
            db, problem_id, user, data.prompt, data.provider
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"AI provider error: {e}")

    return MessageResponse.model_validate(ai_message)


@router.get("/ai/providers", response_model=list[AIProviderInfo])
async def list_providers(
    user: Annotated[User, Depends(require_approved)],
):
    available = registry.list_available()
    return [AIProviderInfo(name=name, available=True) for name in available]
