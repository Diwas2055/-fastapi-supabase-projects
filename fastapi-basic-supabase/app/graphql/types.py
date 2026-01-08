import strawberry
from typing import List, Optional
from datetime import datetime

from app.models.user import UserRole
from app.models.post import PostStatus


@strawberry.enum
class UserRoleEnum(UserRole):
    ADMIN = "admin"
    USER = "user"
    MODERATOR = "moderator"


@strawberry.enum
class PostStatusEnum(PostStatus):
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


@strawberry.type
class User:
    id: str
    supabase_id: str
    email: str
    username: Optional[str]
    full_name: Optional[str]
    bio: Optional[str]
    avatar_url: Optional[str]
    role: UserRoleEnum
    is_active: bool
    is_verified: bool
    email_verified: bool
    created_at: datetime
    updated_at: datetime
    last_login: Optional[datetime]


@strawberry.type
class Post:
    id: str
    title: str
    slug: str
    content: str
    excerpt: Optional[str]
    status: PostStatusEnum
    is_featured: bool
    meta_title: Optional[str]
    meta_description: Optional[str]
    view_count: int
    like_count: int
    author_id: str
    author: User
    created_at: datetime
    updated_at: datetime


@strawberry.input
class UserInput:
    email: str
    username: Optional[str] = None
    full_name: Optional[str] = None
    bio: Optional[str] = None


@strawberry.input
class UserUpdateInput:
    username: Optional[str] = None
    full_name: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None


@strawberry.input
class PostInput:
    title: str
    content: str
    excerpt: Optional[str] = None
    status: PostStatusEnum = PostStatusEnum.DRAFT
    is_featured: bool = False
    meta_title: Optional[str] = None
    meta_description: Optional[str] = None


@strawberry.input
class PostUpdateInput:
    title: Optional[str] = None
    content: Optional[str] = None
    excerpt: Optional[str] = None
    status: Optional[PostStatusEnum] = None
    is_featured: Optional[bool] = None
    meta_title: Optional[str] = None
    meta_description: Optional[str] = None


@strawberry.type
class PaginatedUsers:
    items: List[User]
    total: int
    page: int
    size: int
    pages: int
    has_next: bool
    has_prev: bool


@strawberry.type
class PaginatedPosts:
    items: List[Post]
    total: int
    page: int
    size: int
    pages: int
    has_next: bool
    has_prev: bool


@strawberry.type
class AuthPayload:
    access_token: str
    refresh_token: str
    token_type: str
    expires_in: int
    user: User


@strawberry.type
class SuccessMessage:
    message: str
    success: bool = True
