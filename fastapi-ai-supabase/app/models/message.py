from sqlalchemy import String, Text, ForeignKey, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from typing import Dict, Any, TYPE_CHECKING

from app.database import Base

if TYPE_CHECKING:
    from .conversation import Conversation


class Message(Base):
    __tablename__ = "messages"
    __table_args__ = (
        CheckConstraint(
            "role IN ('user', 'assistant', 'system')", name="check_message_role"
        ),
    )

    # Conversation reference
    conversation_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("conversations.id")
    )
    conversation: Mapped["Conversation"] = relationship(
        "Conversation", back_populates="messages"
    )

    # Message content
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)

    # Metadata
    metadata: Mapped[Dict[str, Any]] = mapped_column(JSONB, default=dict)

    def __repr__(self) -> str:
        return f"<Message(id={self.id}, role={self.role}, conversation_id={self.conversation_id})>"

    @property
    def is_user_message(self) -> bool:
        return self.role == "user"

    @property
    def is_assistant_message(self) -> bool:
        return self.role == "assistant"

    @property
    def is_system_message(self) -> bool:
        return self.role == "system"

    @property
    def word_count(self) -> int:
        return len(self.content.split()) if self.content else 0

    @property
    def char_count(self) -> int:
        return len(self.content) if self.content else 0
