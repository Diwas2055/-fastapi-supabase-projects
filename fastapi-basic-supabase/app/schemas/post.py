from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime
from app.models.post import PostStatus
from app.schemas.user import UserResponse


class PostBase(BaseModel):
    """Base post schema."""

    title: str = Field(..., min_length=1, max_length=255)
    content: str = Field(..., min_length=1)
    excerpt: Optional[str] = None
    meta_title: Optional[str] = Field(None, max_length=255)
    meta_description: Optional[str] = None


class PostCreate(PostBase):
    """Schema for creating a post."""

    status: PostStatus = Field(default=PostStatus.DRAFT)
    is_featured: bool = Field(default=False)


class PostUpdate(BaseModel):
    """Schema for updating a post."""

    title: Optional[str] = Field(None, min_length=1, max_length=255)
    content: Optional[str] = Field(None, min_length=1)
    excerpt: Optional[str] = None
    status: Optional[PostStatus] = None
    is_featured: Optional[bool] = None
    meta_title: Optional[str] = Field(None, max_length=255)
    meta_description: Optional[str] = None


class PostResponse(PostBase):
    """Schema for post response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    slug: str
    status: PostStatus
    is_featured: bool
    view_count: int
    like_count: int
    author_id: str
    author: UserResponse
    created_at: datetime
    updated_at: datetime


class PostFilter(BaseModel):
    """Schema for post filtering."""

    status: Optional[PostStatus] = None
    author_id: Optional[str] = None
    is_featured: Optional[bool] = None
    search: Optional[str] = None

    # Pagination
    page: int = Field(default=1, ge=1)
    size: int = Field(default=10, ge=1, le=100)

    # Sorting
    sort_by: str = Field(default="created_at")
    sort_order: str = Field(default="desc", regex="^(asc|desc)$")
