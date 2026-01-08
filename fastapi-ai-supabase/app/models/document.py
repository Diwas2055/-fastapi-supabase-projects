from sqlalchemy import (
    String,
    Text,
    Boolean,
    ForeignKey,
    Integer,
    BigInteger,
    Enum as SQLEnum,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from enum import Enum
from typing import List, Dict, Any, TYPE_CHECKING

from app.database import Base

if TYPE_CHECKING:
    from .user import User
    from .document_chunk import DocumentChunk
    from .recommendation import Recommendation


class DocumentType(str, Enum):
    PDF = "pdf"
    DOCX = "docx"
    TXT = "txt"
    MD = "md"
    HTML = "html"
    IMAGE = "image"


class ProcessingStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Document(Base):
    __tablename__ = "documents"

    # Content fields
    title: Mapped[str] = mapped_column(String(500), index=True)
    content: Mapped[str] = mapped_column(Text, nullable=True)

    # File information
    file_path: Mapped[str] = mapped_column(String(1000), nullable=True)
    file_size: Mapped[int] = mapped_column(BigInteger, nullable=True)
    file_type: Mapped[DocumentType] = mapped_column(
        SQLEnum(DocumentType), nullable=True
    )
    mime_type: Mapped[str] = mapped_column(String(100), nullable=True)

    # Processing status
    processing_status: Mapped[ProcessingStatus] = mapped_column(
        SQLEnum(ProcessingStatus), default=ProcessingStatus.PENDING
    )

    # Metadata
    metadata: Mapped[Dict[str, Any]] = mapped_column(JSONB, default=dict)

    # Author relationship
    author_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id"))
    author: Mapped["User"] = relationship(
        "User", back_populates="documents", lazy="selectin"
    )

    # Relationships
    chunks: Mapped[List["DocumentChunk"]] = relationship(
        "DocumentChunk",
        back_populates="document",
        lazy="selectin",
        cascade="all, delete-orphan",
    )
    recommendations: Mapped[List["Recommendation"]] = relationship(
        "Recommendation", back_populates="document", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<Document(id={self.id}, title={self.title}, status={self.processing_status})>"

    @property
    def is_processed(self) -> bool:
        return self.processing_status == ProcessingStatus.COMPLETED

    @property
    def is_text_document(self) -> bool:
        return self.file_type in [DocumentType.TXT, DocumentType.MD, DocumentType.HTML]

    @property
    def is_image(self) -> bool:
        return self.file_type == DocumentType.IMAGE

    @property
    def chunk_count(self) -> int:
        return len(self.chunks) if self.chunks else 0
