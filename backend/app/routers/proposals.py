import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import require_admin, require_approved
from app.models.proposal import ProposalStatus
from app.models.user import User
from app.schemas.proposal import (
    ProposalCreate,
    ProposalDetailResponse,
    ProposalListResponse,
    ProposalResponse,
    VoteCreate,
    VoteResponse,
)
from app.services import proposal_service

router = APIRouter(prefix="/api/proposals", tags=["proposals"])


@router.get("", response_model=ProposalListResponse)
async def list_proposals(
    user: Annotated[User, Depends(require_approved)],
    db: Annotated[AsyncSession, Depends(get_db)],
    status: ProposalStatus | None = None,
    skip: int = 0,
    limit: int = 50,
):
    proposals, total = await proposal_service.list_proposals(
        db, status=status, skip=skip, limit=limit
    )
    return ProposalListResponse(
        items=[ProposalResponse.model_validate(p) for p in proposals],
        total=total,
    )


@router.get("/{proposal_id}", response_model=ProposalDetailResponse)
async def get_proposal(
    proposal_id: uuid.UUID,
    user: Annotated[User, Depends(require_approved)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    proposal = await proposal_service.get_proposal(db, proposal_id)
    if proposal is None:
        raise HTTPException(status_code=404, detail="Proposal not found")
    return ProposalDetailResponse.model_validate(proposal)


@router.post("", response_model=ProposalResponse, status_code=201)
async def create_proposal(
    data: ProposalCreate,
    user: Annotated[User, Depends(require_approved)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    proposal = await proposal_service.create_proposal(db, data, user)
    return ProposalResponse.model_validate(proposal)


@router.post("/{proposal_id}/vote", response_model=VoteResponse, status_code=201)
async def vote_on_proposal(
    proposal_id: uuid.UUID,
    data: VoteCreate,
    user: Annotated[User, Depends(require_approved)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    try:
        vote = await proposal_service.cast_vote(db, proposal_id, user, data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return VoteResponse.model_validate(vote)


@router.post("/{proposal_id}/close", response_model=ProposalResponse)
async def close_proposal(
    proposal_id: uuid.UUID,
    admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    proposal_data = await proposal_service.get_proposal(db, proposal_id)
    if proposal_data is None:
        raise HTTPException(status_code=404, detail="Proposal not found")

    from sqlalchemy import select
    from app.models.proposal import ProblemProposal

    result = await db.execute(
        select(ProblemProposal).where(ProblemProposal.id == proposal_id)
    )
    proposal = result.scalar_one()
    proposal.status = ProposalStatus.REJECTED
    await db.flush()

    updated = await proposal_service.get_proposal(db, proposal_id)
    return ProposalResponse.model_validate(updated)
