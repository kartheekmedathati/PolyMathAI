import uuid
from datetime import datetime

from pydantic import BaseModel

from app.models.problem import ProblemStatus
from app.schemas.user import UserResponse


class ProblemCreate(BaseModel):
    title: str
    statement: str
    domain: str
    difficulty_label: str | None = None


class ProblemUpdate(BaseModel):
    title: str | None = None
    statement: str | None = None
    status: ProblemStatus | None = None
    difficulty_label: str | None = None


class ProblemResponse(BaseModel):
    id: uuid.UUID
    title: str
    statement: str
    domain: str
    difficulty_label: str | None
    status: ProblemStatus
    created_by: uuid.UUID
    created_by_user: UserResponse | None = None
    created_at: datetime
    message_count: int = 0

    model_config = {"from_attributes": True}


class ProblemListResponse(BaseModel):
    items: list[ProblemResponse]
    total: int
