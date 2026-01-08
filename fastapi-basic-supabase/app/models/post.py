from sqlalchemy import String, Text, Boolean, ForeignKey, Integer, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from enum import Enum
from typing import TYPE_CHECKING

from app.database import Base

if TYPE_CHECKING:
    from .user import User


class PostStatus(str, Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class Post(Base):
    __tablename__ = "posts"

    # Content fields
    title: Mapped[str] = mapped_column(String(255), index=True)
    slug: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    content: Mapped[str] = mapped_column(Text)
    excerpt: Mapped[str] = mapped_column(Text, nullable=True)

    # Status and visibility
    status: Mapped[PostStatus] = mapped_column(
        SQLEnum(PostStatus), default=PostStatus.DRAFT
    )
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False)

    # SEO fields
    meta_title: Mapped[str] = mapped_column(String(255), nullable=True)
    meta_description: Mapped[str] = mapped_column(Text, nullable=True)

    # Engagement metrics
    view_count: Mapped[int] = mapped_column(Integer, default=0)
    like_count: Mapped[int] = mapped_column(Integer, default=0)

    # Author relationship
    author_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"))
    author: Mapped["User"] = relationship(
        "User", back_populates="posts", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<Post(id={self.id}, title={self.title}, status={self.status})>"

    @property
    def is_published(self) -> bool:
        return self.status == PostStatus.PUBLISHED

    @property
    def is_draft(self) -> bool:
        return self.status == PostStatus.DRAFT
