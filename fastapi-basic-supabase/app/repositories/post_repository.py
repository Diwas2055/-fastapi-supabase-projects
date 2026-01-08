from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, update
from sqlalchemy.orm import selectinload
from typing import Optional, List, Dict, Any
import re

from app.models.post import Post, PostStatus
from app.repositories.base_repository import BaseRepository


class PostRepository(BaseRepository[Post]):
    """Repository for Post model."""

    def __init__(self, db: AsyncSession):
        super().__init__(Post, db)

    async def get_with_author(self, id: str) -> Optional[Post]:
        """Get post with author information."""
        stmt = (
            select(Post)
            .options(selectinload(Post.author))
            .where(and_(Post.id == id, Post.is_deleted == False))
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_slug(self, slug: str) -> Optional[Post]:
        """Get post by slug."""
        stmt = (
            select(Post)
            .options(selectinload(Post.author))
            .where(and_(Post.slug == slug, Post.is_deleted == False))
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_published_posts(
        self, skip: int = 0, limit: int = 10, author_id: Optional[str] = None
    ) -> List[Post]:
        """Get published posts."""
        stmt = (
            select(Post)
            .options(selectinload(Post.author))
            .where(and_(Post.status == PostStatus.PUBLISHED, Post.is_deleted == False))
        )

        if author_id:
            stmt = stmt.where(Post.author_id == author_id)

        stmt = stmt.order_by(Post.created_at.desc()).offset(skip).limit(limit)

        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def get_featured_posts(self, limit: int = 5) -> List[Post]:
        """Get featured posts."""
        stmt = (
            select(Post)
            .options(selectinload(Post.author))
            .where(
                and_(
                    Post.is_featured == True,
                    Post.status == PostStatus.PUBLISHED,
                    Post.is_deleted == False,
                )
            )
            .order_by(Post.created_at.desc())
            .limit(limit)
        )

        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def search_posts(
        self, query: str, status: Optional[PostStatus] = None, limit: int = 10
    ) -> List[Post]:
        """Search posts by title and content."""
        search_term = f"%{query}%"
        stmt = (
            select(Post)
            .options(selectinload(Post.author))
            .where(
                and_(
                    Post.is_deleted == False,
                    or_(
                        Post.title.ilike(search_term),
                        Post.content.ilike(search_term),
                        Post.excerpt.ilike(search_term),
                    ),
                )
            )
        )

        if status:
            stmt = stmt.where(Post.status == status)

        stmt = stmt.order_by(Post.created_at.desc()).limit(limit)

        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def get_posts_by_author(
        self,
        author_id: str,
        status: Optional[PostStatus] = None,
        skip: int = 0,
        limit: int = 10,
    ) -> List[Post]:
        """Get posts by author."""
        stmt = (
            select(Post)
            .options(selectinload(Post.author))
            .where(and_(Post.author_id == author_id, Post.is_deleted == False))
        )

        if status:
            stmt = stmt.where(Post.status == status)

        stmt = stmt.order_by(Post.created_at.desc()).offset(skip).limit(limit)

        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def increment_view_count(self, post_id: str) -> bool:
        """Increment post view count."""
        stmt = (
            update(Post)
            .where(and_(Post.id == post_id, Post.is_deleted == False))
            .values(view_count=Post.view_count + 1)
        )

        result = await self.db.execute(stmt)
        await self.db.commit()
        return result.rowcount > 0

    async def increment_like_count(self, post_id: str) -> bool:
        """Increment post like count."""
        stmt = (
            update(Post)
            .where(and_(Post.id == post_id, Post.is_deleted == False))
            .values(like_count=Post.like_count + 1)
        )

        result = await self.db.execute(stmt)
        await self.db.commit()
        return result.rowcount > 0

    def generate_slug(self, title: str) -> str:
        """Generate URL-friendly slug from title."""
        # Convert to lowercase and replace spaces with hyphens
        slug = re.sub(r"[^\w\s-]", "", title.lower())
        slug = re.sub(r"[-\s]+", "-", slug)
        return slug.strip("-")

    async def ensure_unique_slug(self, slug: str, post_id: Optional[str] = None) -> str:
        """Ensure slug is unique by appending number if needed."""
        original_slug = slug
        counter = 1

        while True:
            stmt = select(func.count(Post.id)).where(
                and_(Post.slug == slug, Post.is_deleted == False)
            )

            if post_id:
                stmt = stmt.where(Post.id != post_id)

            result = await self.db.execute(stmt)
            count = result.scalar()

            if count == 0:
                return slug

            slug = f"{original_slug}-{counter}"
            counter += 1
