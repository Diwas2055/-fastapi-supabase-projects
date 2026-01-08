from sqlalchemy import String, Float, Text, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from typing import Dict, Any, TYPE_CHECKING

from app.database import Base

if TYPE_CHECKING:
    from .user import User
    from .document import Document


class Recommendation(Base):
    __tablename__ = "recommendations"
    __table_args__ = (
        UniqueConstraint(
            "user_id", "document_id", name="uq_user_document_recommendation"
        ),
    )

    # User and document references
    user_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id"))
    user: Mapped["User"] = relationship("User", back_populates="recommendations")

    document_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("documents.id")
    )
    document: Mapped["Document"] = relationship(
        "Document", back_populates="recommendations"
    )

    # Recommendation information
    score: Mapped[float] = mapped_column(Float, nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=True)

    # Metadata
    metadata: Mapped[Dict[str, Any]] = mapped_column(JSONB, default=dict)

    def __repr__(self) -> str:
        return f"<Recommendation(id={self.id}, user_id={self.user_id}, document_id={self.document_id}, score={self.score})>"

    @property
    def is_high_confidence(self) -> bool:
        return self.score >= 0.8

    @property
    def is_medium_confidence(self) -> bool:
        return 0.6 <= self.score < 0.8

    @property
    def is_low_confidence(self) -> bool:
        return self.score < 0.6

    @property
    def confidence_level(self) -> str:
        if self.is_high_confidence:
            return "high"
        elif self.is_medium_confidence:
            return "medium"
        else:
            return "low"
