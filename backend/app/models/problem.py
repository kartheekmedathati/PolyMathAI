import enum
import uuid

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class ProblemStatus(str, enum.Enum):
    OPEN = "open"
    SOLVED = "solved"
    ARCHIVED = "archived"


class Problem(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "problems"

    title: Mapped[str] = mapped_column(String(500))
    statement: Mapped[str] = mapped_column(Text)
    domain: Mapped[str] = mapped_column(String(100), index=True)
    difficulty_label: Mapped[str | None] = mapped_column(String(50))
    status: Mapped[ProblemStatus] = mapped_column(
        String(20), default=ProblemStatus.OPEN
    )
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))

    # Relationships
    created_by_user: Mapped["User"] = relationship(back_populates="problems_created")  # noqa: F821
    messages: Mapped[list["Message"]] = relationship(back_populates="problem")  # noqa: F821

    def __repr__(self) -> str:
        return f"<Problem {self.title[:50]}>"
