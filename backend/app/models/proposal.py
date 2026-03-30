import enum
import uuid

from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class ProposalStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class VoteType(str, enum.Enum):
    APPROVE = "approve"
    REJECT = "reject"


class ProblemProposal(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "proposals"

    title: Mapped[str] = mapped_column(String(500))
    statement: Mapped[str] = mapped_column(Text)
    domain: Mapped[str] = mapped_column(String(100))
    motivation: Mapped[str] = mapped_column(Text)
    status: Mapped[ProposalStatus] = mapped_column(
        String(20), default=ProposalStatus.PENDING
    )
    required_votes: Mapped[int] = mapped_column(default=3)
    proposer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    promoted_problem_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("problems.id"), nullable=True
    )

    # Relationships
    proposer: Mapped["User"] = relationship(back_populates="proposals")  # noqa: F821
    votes: Mapped[list["ProposalVote"]] = relationship(back_populates="proposal")


class ProposalVote(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "proposal_votes"
    __table_args__ = (
        UniqueConstraint("proposal_id", "voter_id", name="uq_one_vote_per_user"),
    )

    proposal_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("proposals.id"), index=True
    )
    voter_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    vote: Mapped[VoteType] = mapped_column(String(20))
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relationships
    proposal: Mapped["ProblemProposal"] = relationship(back_populates="votes")
    voter: Mapped["User"] = relationship(back_populates="votes")  # noqa: F821
