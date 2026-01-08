from sqlalchemy import String, Text, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from typing import Dict, Any, TYPE_CHECKING

from app.database import Base

if TYPE_CHECKING:
    from .user import User


class SearchQuery(Base):
    __tablename__ = "search_queries"

    # User reference (nullable for anonymous searches)
    user_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("users.id"), nullable=True
    )
    user: Mapped["User"] = relationship("User", back_populates="search_queries")

    # Query information
    query: Mapped[str] = mapped_column(Text, nullable=False)
    results_count: Mapped[int] = mapped_column(Integer, default=0)
    response_time_ms: Mapped[int] = mapped_column(Integer, nullable=True)

    # Metadata
    metadata: Mapped[Dict[str, Any]] = mapped_column(JSONB, default=dict)

    def __repr__(self) -> str:
        return f"<SearchQuery(id={self.id}, query={self.query[:50]}...)>"

    @property
    def is_anonymous(self) -> bool:
        return self.user_id is None

    @property
    def response_time_seconds(self) -> float:
        return self.response_time_ms / 1000.0 if self.response_time_ms else 0.0

    @property
    def query_length(self) -> int:
        return len(self.query) if self.query else 0
