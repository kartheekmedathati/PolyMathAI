import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.message import Message
from app.models.problem import Problem, ProblemStatus
from app.models.user import User
from app.schemas.problem import ProblemCreate, ProblemUpdate


async def list_problems(
    db: AsyncSession,
    domain: str | None = None,
    status: ProblemStatus | None = None,
    skip: int = 0,
    limit: int = 50,
) -> tuple[list[Problem], int]:
    query = select(Problem).options(selectinload(Problem.created_by_user))
    count_query = select(func.count()).select_from(Problem)

    if domain:
        query = query.where(Problem.domain == domain)
        count_query = count_query.where(Problem.domain == domain)
    if status:
        query = query.where(Problem.status == status)
        count_query = count_query.where(Problem.status == status)

    query = query.order_by(Problem.created_at.desc()).offset(skip).limit(limit)

    result = await db.execute(query)
    problems = list(result.scalars().all())

    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0

    return problems, total


async def get_problem(db: AsyncSession, problem_id: uuid.UUID) -> Problem | None:
    result = await db.execute(
        select(Problem)
        .options(selectinload(Problem.created_by_user))
        .where(Problem.id == problem_id)
    )
    return result.scalar_one_or_none()


async def create_problem(
    db: AsyncSession, data: ProblemCreate, creator: User
) -> Problem:
    problem = Problem(
        title=data.title,
        statement=data.statement,
        domain=data.domain,
        difficulty_label=data.difficulty_label,
        created_by=creator.id,
    )
    db.add(problem)
    await db.flush()
    await db.refresh(problem, attribute_names=["created_by_user"])
    return problem


async def update_problem(
    db: AsyncSession, problem_id: uuid.UUID, data: ProblemUpdate
) -> Problem | None:
    problem = await get_problem(db, problem_id)
    if problem is None:
        return None

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(problem, key, value)

    await db.flush()
    return problem
