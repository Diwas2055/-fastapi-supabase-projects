from sqlalchemy import String, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from typing import List, Dict, Any, TYPE_CHECKING

from app.database import Base

if TYPE_CHECKING:
    from .user import User
    from .message import Message


class Conversation(Base):
    __tablename__ = "conversations"

    # Basic information
    title: Mapped[str] = mapped_column(String(500), nullable=True)
    system_prompt: Mapped[str] = mapped_column(Text, nullable=True)

    # User relationship
    user_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id"))
    user: Mapped["User"] = relationship("User", back_populates="conversations")

    # Metadata
    metadata: Mapped[Dict[str, Any]] = mapped_column(JSONB, default=dict)

    # Relationships
    messages: Mapped[List["Message"]] = relationship(
        "Message",
        back_populates="conversation",
        lazy="selectin",
        cascade="all, delete-orphan",
        order_by="Message.created_at",
    )

    def __repr__(self) -> str:
        return (
            f"<Conversation(id={self.id}, title={self.title}, user_id={self.user_id})>"
        )

    @property
    def message_count(self) -> int:
        return len(self.messages) if self.messages else 0

    @property
    def last_message(self) -> "Message":
        return self.messages[-1] if self.messages else None

    @property
    def display_title(self) -> str:
        if self.title:
            return self.title
        elif self.messages:
            # Use first user message as title
            for message in self.messages:
                if message.role == "user":
                    return (
                        message.content[:50] + "..."
                        if len(message.content) > 50
                        else message.content
                    )
        return "New Conversation"
