import uuid

from sqlalchemy import Boolean, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class Message(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "messages"

    problem_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("problems.id"), index=True
    )
    author_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("users.id"), nullable=True
    )
    content: Mapped[str] = mapped_column(Text)
    is_ai_response: Mapped[bool] = mapped_column(Boolean, default=False)
    ai_provider: Mapped[str | None] = mapped_column(String(50), nullable=True)
    ai_prompt: Mapped[str | None] = mapped_column(Text, nullable=True)
    parent_message_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("messages.id"), nullable=True
    )

    # Relationships
    problem: Mapped["Problem"] = relationship(back_populates="messages")  # noqa: F821
    author: Mapped["User | None"] = relationship(back_populates="messages")  # noqa: F821
    parent: Mapped["Message | None"] = relationship(
        back_populates="replies",
        remote_side="Message.id",
        foreign_keys=[parent_message_id],
    )
    replies: Mapped[list["Message"]] = relationship(
        back_populates="parent",
        foreign_keys=[parent_message_id],
    )

    def __repr__(self) -> str:
        kind = "AI" if self.is_ai_response else "Human"
        return f"<Message {kind} {str(self.id)[:8]}>"
