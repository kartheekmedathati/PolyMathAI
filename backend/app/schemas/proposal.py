import uuid
from datetime import datetime

from pydantic import BaseModel

from app.models.proposal import ProposalStatus, VoteType
from app.schemas.user import UserResponse


class ProposalCreate(BaseModel):
    title: str
    statement: str
    domain: str
    motivation: str


class VoteCreate(BaseModel):
    vote: VoteType
    comment: str | None = None


class VoteResponse(BaseModel):
    id: uuid.UUID
    voter_id: uuid.UUID
    voter: UserResponse | None = None
    vote: VoteType
    comment: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ProposalResponse(BaseModel):
    id: uuid.UUID
    title: str
    statement: str
    domain: str
    motivation: str
    status: ProposalStatus
    required_votes: int
    proposer_id: uuid.UUID
    proposer: UserResponse | None = None
    promoted_problem_id: uuid.UUID | None
    approve_count: int = 0
    reject_count: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}


class ProposalDetailResponse(ProposalResponse):
    votes: list[VoteResponse] = []


class ProposalListResponse(BaseModel):
    items: list[ProposalResponse]
    total: int
