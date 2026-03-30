import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.problem import Problem
from app.models.proposal import (
    ProblemProposal,
    ProposalStatus,
    ProposalVote,
    VoteType,
)
from app.models.user import User
from app.schemas.proposal import ProposalCreate, VoteCreate


async def list_proposals(
    db: AsyncSession,
    status: ProposalStatus | None = None,
    skip: int = 0,
    limit: int = 50,
) -> tuple[list[dict], int]:
    query = select(ProblemProposal).options(selectinload(ProblemProposal.proposer))
    count_query = select(func.count()).select_from(ProblemProposal)

    if status:
        query = query.where(ProblemProposal.status == status)
        count_query = count_query.where(ProblemProposal.status == status)

    query = query.order_by(ProblemProposal.created_at.desc()).offset(skip).limit(limit)

    result = await db.execute(query)
    proposals = list(result.scalars().all())

    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0

    enriched = []
    for p in proposals:
        vote_counts = await _get_vote_counts(db, p.id)
        enriched.append({**_proposal_to_dict(p), **vote_counts})

    return enriched, total


async def get_proposal(
    db: AsyncSession, proposal_id: uuid.UUID
) -> dict | None:
    result = await db.execute(
        select(ProblemProposal)
        .options(
            selectinload(ProblemProposal.proposer),
            selectinload(ProblemProposal.votes).selectinload(ProposalVote.voter),
        )
        .where(ProblemProposal.id == proposal_id)
    )
    proposal = result.scalar_one_or_none()
    if proposal is None:
        return None

    vote_counts = await _get_vote_counts(db, proposal.id)
    return {**_proposal_to_dict(proposal), "votes": proposal.votes, **vote_counts}


async def create_proposal(
    db: AsyncSession, data: ProposalCreate, proposer: User
) -> ProblemProposal:
    from app.config import settings

    proposal = ProblemProposal(
        title=data.title,
        statement=data.statement,
        domain=data.domain,
        motivation=data.motivation,
        proposer_id=proposer.id,
        required_votes=settings.proposal_approval_threshold,
    )
    db.add(proposal)
    await db.flush()
    await db.refresh(proposal, attribute_names=["proposer"])
    return proposal


async def cast_vote(
    db: AsyncSession,
    proposal_id: uuid.UUID,
    voter: User,
    data: VoteCreate,
) -> ProposalVote:
    # Check proposal exists and is pending
    result = await db.execute(
        select(ProblemProposal).where(ProblemProposal.id == proposal_id)
    )
    proposal = result.scalar_one_or_none()
    if proposal is None:
        raise ValueError("Proposal not found")
    if proposal.status != ProposalStatus.PENDING:
        raise ValueError("Proposal is no longer accepting votes")
    if proposal.proposer_id == voter.id:
        raise ValueError("Cannot vote on your own proposal")

    # Check not already voted
    existing = await db.execute(
        select(ProposalVote).where(
            ProposalVote.proposal_id == proposal_id,
            ProposalVote.voter_id == voter.id,
        )
    )
    if existing.scalar_one_or_none():
        raise ValueError("Already voted on this proposal")

    vote = ProposalVote(
        proposal_id=proposal_id,
        voter_id=voter.id,
        vote=data.vote,
        comment=data.comment,
    )
    db.add(vote)
    await db.flush()

    # Check if threshold met
    if data.vote == VoteType.APPROVE:
        counts = await _get_vote_counts(db, proposal_id)
        if counts["approve_count"] >= proposal.required_votes:
            await _promote_proposal(db, proposal)

    await db.refresh(vote, attribute_names=["voter"])
    return vote


async def _promote_proposal(db: AsyncSession, proposal: ProblemProposal) -> None:
    problem = Problem(
        title=proposal.title,
        statement=proposal.statement,
        domain=proposal.domain,
        created_by=proposal.proposer_id,
    )
    db.add(problem)
    await db.flush()

    proposal.status = ProposalStatus.APPROVED
    proposal.promoted_problem_id = problem.id


async def _get_vote_counts(db: AsyncSession, proposal_id: uuid.UUID) -> dict:
    approve_result = await db.execute(
        select(func.count())
        .select_from(ProposalVote)
        .where(
            ProposalVote.proposal_id == proposal_id,
            ProposalVote.vote == VoteType.APPROVE,
        )
    )
    reject_result = await db.execute(
        select(func.count())
        .select_from(ProposalVote)
        .where(
            ProposalVote.proposal_id == proposal_id,
            ProposalVote.vote == VoteType.REJECT,
        )
    )
    return {
        "approve_count": approve_result.scalar() or 0,
        "reject_count": reject_result.scalar() or 0,
    }


def _proposal_to_dict(proposal: ProblemProposal) -> dict:
    return {
        "id": proposal.id,
        "title": proposal.title,
        "statement": proposal.statement,
        "domain": proposal.domain,
        "motivation": proposal.motivation,
        "status": proposal.status,
        "required_votes": proposal.required_votes,
        "proposer_id": proposal.proposer_id,
        "proposer": proposal.proposer,
        "promoted_problem_id": proposal.promoted_problem_id,
        "created_at": proposal.created_at,
    }
