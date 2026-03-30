import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import require_admin, require_approved
from app.models.problem import ProblemStatus
from app.models.user import User
from app.schemas.problem import (
    ProblemCreate,
    ProblemListResponse,
    ProblemResponse,
    ProblemUpdate,
)
from app.services import problem_service

router = APIRouter(prefix="/api/problems", tags=["problems"])


@router.get("", response_model=ProblemListResponse)
async def list_problems(
    user: Annotated[User, Depends(require_approved)],
    db: Annotated[AsyncSession, Depends(get_db)],
    domain: str | None = None,
    status: ProblemStatus | None = None,
    skip: int = 0,
    limit: int = 50,
):
    problems, total = await problem_service.list_problems(
        db, domain=domain, status=status, skip=skip, limit=limit
    )
    return ProblemListResponse(
        items=[ProblemResponse.model_validate(p) for p in problems],
        total=total,
    )


@router.get("/{problem_id}", response_model=ProblemResponse)
async def get_problem(
    problem_id: uuid.UUID,
    user: Annotated[User, Depends(require_approved)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    problem = await problem_service.get_problem(db, problem_id)
    if problem is None:
        raise HTTPException(status_code=404, detail="Problem not found")
    return ProblemResponse.model_validate(problem)


@router.post("", response_model=ProblemResponse, status_code=201)
async def create_problem(
    data: ProblemCreate,
    admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    problem = await problem_service.create_problem(db, data, admin)
    return ProblemResponse.model_validate(problem)


@router.patch("/{problem_id}", response_model=ProblemResponse)
async def update_problem(
    problem_id: uuid.UUID,
    data: ProblemUpdate,
    admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    problem = await problem_service.update_problem(db, problem_id, data)
    if problem is None:
        raise HTTPException(status_code=404, detail="Problem not found")
    return ProblemResponse.model_validate(problem)
