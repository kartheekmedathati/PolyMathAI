import uuid
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import require_approved
from app.models.user import User
from app.schemas.message import MessageCreate, MessageListResponse, MessageResponse
from app.services import message_service, problem_service

router = APIRouter(prefix="/api/problems/{problem_id}/messages", tags=["messages"])


@router.get("", response_model=MessageListResponse)
async def list_messages(
    problem_id: uuid.UUID,
    user: Annotated[User, Depends(require_approved)],
    db: Annotated[AsyncSession, Depends(get_db)],
    cursor: str | None = None,
    limit: int = 50,
):
    problem = await problem_service.get_problem(db, problem_id)
    if problem is None:
        raise HTTPException(status_code=404, detail="Problem not found")

    cursor_dt = datetime.fromisoformat(cursor) if cursor else None
    messages, next_cursor = await message_service.list_messages(
        db, problem_id, cursor=cursor_dt, limit=limit
    )

    return MessageListResponse(
        items=[MessageResponse.model_validate(m) for m in messages],
        next_cursor=next_cursor,
    )


@router.post("", response_model=MessageResponse, status_code=201)
async def create_message(
    problem_id: uuid.UUID,
    data: MessageCreate,
    user: Annotated[User, Depends(require_approved)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    problem = await problem_service.get_problem(db, problem_id)
    if problem is None:
        raise HTTPException(status_code=404, detail="Problem not found")

    message = await message_service.create_message(
        db,
        problem_id,
        data.content,
        author=user,
        parent_message_id=data.parent_message_id,
    )
    return MessageResponse.model_validate(message)
