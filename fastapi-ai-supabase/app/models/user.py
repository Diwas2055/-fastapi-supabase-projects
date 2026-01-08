from sqlalchemy import String, Boolean, DateTime, Text, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
from enum import Enum
from typing import List, TYPE_CHECKING

from app.database import Base

if TYPE_CHECKING:
    from .document import Document
    from .conversation import Conversation
    from .search_query import SearchQuery
    from .recommendation import Recommendation


class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"
    MODERATOR = "moderator"


class User(Base):
    __tablename__ = "users"

    # Supabase auth fields
    supabase_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), unique=True, index=True
    )
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    email_verified: Mapped[bool] = mapped_column(Boolean, default=False)

    # Profile fields
    username: Mapped[str] = mapped_column(
        String(100), unique=True, index=True, nullable=True
    )
    full_name: Mapped[str] = mapped_column(String(255), nullable=True)
    avatar_url: Mapped[str] = mapped_column(String(500), nullable=True)
    bio: Mapped[str] = mapped_column(Text, nullable=True)

    # Role and permissions
    role: Mapped[UserRole] = mapped_column(SQLEnum(UserRole), default=UserRole.USER)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)

    # Timestamps
    last_login: Mapped[datetime] = mapped_column(DateTime, nullable=True)

    # Relationships
    documents: Mapped[List["Document"]] = relationship(
        "Document", back_populates="author", lazy="selectin"
    )
    conversations: Mapped[List["Conversation"]] = relationship(
        "Conversation", back_populates="user", lazy="selectin"
    )
    search_queries: Mapped[List["SearchQuery"]] = relationship(
        "SearchQuery", back_populates="user", lazy="selectin"
    )
    recommendations: Mapped[List["Recommendation"]] = relationship(
        "Recommendation", back_populates="user", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<User(id={self.id}, email={self.email}, role={self.role})>"

    @property
    def is_admin(self) -> bool:
        return self.role == UserRole.ADMIN

    @property
    def is_moderator(self) -> bool:
        return self.role in [UserRole.ADMIN, UserRole.MODERATOR]
