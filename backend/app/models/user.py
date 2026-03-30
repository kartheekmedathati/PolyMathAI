import enum
import uuid

from sqlalchemy import String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class UserRole(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    ADMIN = "admin"


class User(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint("oauth_provider", "oauth_id", name="uq_user_oauth"),
    )

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    display_name: Mapped[str] = mapped_column(String(255))
    avatar_url: Mapped[str | None] = mapped_column(String(512))
    role: Mapped[UserRole] = mapped_column(
        String(20), default=UserRole.PENDING
    )
    password_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    oauth_provider: Mapped[str] = mapped_column(String(50), default="local")
    oauth_id: Mapped[str] = mapped_column(String(255), default="")

    # Relationships
    messages: Mapped[list["Message"]] = relationship(back_populates="author")  # noqa: F821
    problems_created: Mapped[list["Problem"]] = relationship(back_populates="created_by_user")  # noqa: F821
    proposals: Mapped[list["ProblemProposal"]] = relationship(back_populates="proposer")  # noqa: F821
    votes: Mapped[list["ProposalVote"]] = relationship(back_populates="voter")  # noqa: F821

    def __repr__(self) -> str:
        return f"<User {self.display_name} ({self.role.value})>"
