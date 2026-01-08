from sqlalchemy import String, Text, Integer, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from pgvector.sqlalchemy import Vector
from typing import List, Dict, Any, TYPE_CHECKING

from app.database import Base

if TYPE_CHECKING:
    from .document import Document


class DocumentChunk(Base):
    __tablename__ = "document_chunks"
    __table_args__ = (
        UniqueConstraint("document_id", "chunk_index", name="uq_document_chunk_index"),
    )

    # Document reference
    document_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("documents.id")
    )
    document: Mapped["Document"] = relationship("Document", back_populates="chunks")

    # Chunk information
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)

    # Vector embedding
    embedding: Mapped[List[float]] = mapped_column(Vector(1536), nullable=True)

    # Metadata
    metadata: Mapped[Dict[str, Any]] = mapped_column(JSONB, default=dict)

    def __repr__(self) -> str:
        return f"<DocumentChunk(id={self.id}, document_id={self.document_id}, index={self.chunk_index})>"

    @property
    def has_embedding(self) -> bool:
        return self.embedding is not None

    @property
    def word_count(self) -> int:
        return len(self.content.split()) if self.content else 0

    @property
    def char_count(self) -> int:
        return len(self.content) if self.content else 0
