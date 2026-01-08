from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.database import get_db
from app.schemas.post import PostCreate, PostUpdate, PostResponse, PostFilter
from app.schemas.common import PaginatedResponse
from app.repositories.post_repository import PostRepository
from app.auth.dependencies import get_current_active_user, get_optional_user
from app.models.user import User
from app.models.post import PostStatus

router = APIRouter()


@router.post("/", response_model=PostResponse)
async def create_post(
    post_data: PostCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new post."""
    post_repo = PostRepository(db)

    # Generate slug from title
    slug = post_repo.generate_slug(post_data.title)
    unique_slug = await post_repo.ensure_unique_slug(slug)

    # Create post
    post_dict = post_data.model_dump()
    post_dict["slug"] = unique_slug
    post_dict["author_id"] = current_user.id

    post = await post_repo.create(post_dict, created_by=current_user.id)

    # Load with author
    return await post_repo.get_with_author(post.id)


@router.get("/", response_model=PaginatedResponse[PostResponse])
async def get_posts(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    status: Optional[PostStatus] = Query(None),
    author_id: Optional[str] = Query(None),
    is_featured: Optional[bool] = Query(None),
    search: Optional[str] = Query(None),
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc", regex="^(asc|desc)$"),
    current_user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    """Get posts with pagination and filtering."""
    post_repo = PostRepository(db)

    skip = (page - 1) * size
    filters = {}

    # Non-authenticated users can only see published posts
    if not current_user:
        filters["status"] = PostStatus.PUBLISHED
    elif status:
        filters["status"] = status

    if author_id:
        filters["author_id"] = author_id
    if is_featured is not None:
        filters["is_featured"] = is_featured

    if search:
        posts = await post_repo.search_posts(
            search, status=filters.get("status"), limit=size
        )
        total = len(posts)
    else:
        posts = await post_repo.get_multi(
            skip=skip,
            limit=size,
            filters=filters,
            order_by=sort_by,
            order_desc=(sort_order == "desc"),
        )
        total = await post_repo.count(filters)

    pages = (total + size - 1) // size

    return PaginatedResponse(
        items=posts,
        total=total,
        page=page,
        size=size,
        pages=pages,
        has_next=page < pages,
        has_prev=page > 1,
    )


@router.get("/featured", response_model=List[PostResponse])
async def get_featured_posts(
    limit: int = Query(5, ge=1, le=20), db: AsyncSession = Depends(get_db)
):
    """Get featured posts."""
    post_repo = PostRepository(db)
    return await post_repo.get_featured_posts(limit)


@router.get("/{post_id}", response_model=PostResponse)
async def get_post(
    post_id: str,
    current_user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    """Get post by ID."""
    post_repo = PostRepository(db)

    post = await post_repo.get_with_author(post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )

    # Check if user can view this post
    if post.status != PostStatus.PUBLISHED and (
        not current_user
        or (current_user.id != post.author_id and not current_user.is_moderator)
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to view this post",
        )

    # Increment view count for published posts
    if post.status == PostStatus.PUBLISHED:
        await post_repo.increment_view_count(post_id)

    return post


@router.get("/slug/{slug}", response_model=PostResponse)
async def get_post_by_slug(
    slug: str,
    current_user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    """Get post by slug."""
    post_repo = PostRepository(db)

    post = await post_repo.get_by_slug(slug)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )

    # Check if user can view this post
    if post.status != PostStatus.PUBLISHED and (
        not current_user
        or (current_user.id != post.author_id and not current_user.is_moderator)
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to view this post",
        )

    # Increment view count for published posts
    if post.status == PostStatus.PUBLISHED:
        await post_repo.increment_view_count(post.id)

    return post


@router.put("/{post_id}", response_model=PostResponse)
async def update_post(
    post_id: str,
    post_update: PostUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Update post."""
    post_repo = PostRepository(db)

    # Get existing post
    post = await post_repo.get(post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )

    # Check permissions
    if post.author_id != current_user.id and not current_user.is_moderator:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to update this post",
        )

    # Update slug if title changed
    update_data = post_update.model_dump(exclude_unset=True)
    if "title" in update_data:
        new_slug = post_repo.generate_slug(update_data["title"])
        unique_slug = await post_repo.ensure_unique_slug(new_slug, post_id)
        update_data["slug"] = unique_slug

    # Update post
    updated_post = await post_repo.update(
        post_id, update_data, updated_by=current_user.id
    )

    return await post_repo.get_with_author(updated_post.id)


@router.delete("/{post_id}")
async def delete_post(
    post_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete post."""
    post_repo = PostRepository(db)

    # Get existing post
    post = await post_repo.get(post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )

    # Check permissions
    if post.author_id != current_user.id and not current_user.is_moderator:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to delete this post",
        )

    # Soft delete post
    success = await post_repo.delete(post_id, soft_delete=True)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Failed to delete post"
        )

    return {"message": "Post deleted successfully"}


@router.post("/{post_id}/like")
async def like_post(
    post_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Like a post."""
    post_repo = PostRepository(db)

    # Check if post exists and is published
    post = await post_repo.get(post_id)
    if not post or post.status != PostStatus.PUBLISHED:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )

    # Increment like count
    success = await post_repo.increment_like_count(post_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Failed to like post"
        )

    return {"message": "Post liked successfully"}


@router.get("/author/{author_id}", response_model=List[PostResponse])
async def get_posts_by_author(
    author_id: str,
    status: Optional[PostStatus] = Query(None),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    """Get posts by author."""
    post_repo = PostRepository(db)

    skip = (page - 1) * size

    # Non-authenticated users can only see published posts
    if not current_user and status != PostStatus.PUBLISHED:
        status = PostStatus.PUBLISHED

    posts = await post_repo.get_posts_by_author(
        author_id=author_id, status=status, skip=skip, limit=size
    )

    return posts
