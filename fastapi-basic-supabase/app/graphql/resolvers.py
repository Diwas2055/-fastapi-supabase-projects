import strawberry
from typing import List, Optional
from fastapi import HTTPException, status

from app.graphql.context import GraphQLContext
from app.graphql.types import (
    User,
    Post,
    PaginatedUsers,
    PaginatedPosts,
    UserInput,
    UserUpdateInput,
    PostInput,
    PostUpdateInput,
    AuthPayload,
    SuccessMessage,
    UserRoleEnum,
    PostStatusEnum,
)
from app.repositories.user_repository import UserRepository
from app.repositories.post_repository import PostRepository
from app.auth.supabase_auth import supabase_auth
from app.auth.jwt_handler import jwt_handler
from app.models.user import UserRole
from app.models.post import PostStatus


def require_auth(context: GraphQLContext):
    """Require authentication for GraphQL resolver."""
    if not context.current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required"
        )
    return context.current_user


def require_roles(context: GraphQLContext, allowed_roles: List[UserRole]):
    """Require specific roles for GraphQL resolver."""
    user = require_auth(context)
    if user.role not in allowed_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions"
        )
    return user


@strawberry.type
class Query:

    @strawberry.field
    async def me(self, info: strawberry.Info[GraphQLContext, None]) -> Optional[User]:
        """Get current user profile."""
        context = info.context
        if not context.current_user:
            return None

        return User(
            id=context.current_user.id,
            supabase_id=context.current_user.supabase_id,
            email=context.current_user.email,
            username=context.current_user.username,
            full_name=context.current_user.full_name,
            bio=context.current_user.bio,
            avatar_url=context.current_user.avatar_url,
            role=context.current_user.role,
            is_active=context.current_user.is_active,
            is_verified=context.current_user.is_verified,
            email_verified=context.current_user.email_verified,
            created_at=context.current_user.created_at,
            updated_at=context.current_user.updated_at,
            last_login=context.current_user.last_login,
        )

    @strawberry.field
    async def users(
        self,
        info: strawberry.Info[GraphQLContext, None],
        page: int = 1,
        size: int = 10,
        search: Optional[str] = None,
        role: Optional[UserRoleEnum] = None,
    ) -> PaginatedUsers:
        """Get users with pagination (Admin/Moderator only)."""
        context = info.context
        require_roles(context, [UserRole.ADMIN, UserRole.MODERATOR])

        user_repo = UserRepository(context.db)
        skip = (page - 1) * size
        filters = {}

        if role:
            filters["role"] = role.value

        if search:
            users = await user_repo.search_users(search, limit=size)
            total = len(users)
        else:
            users = await user_repo.get_multi(
                skip=skip,
                limit=size,
                filters=filters,
                order_by="created_at",
                order_desc=True,
            )
            total = await user_repo.count(filters)

        pages = (total + size - 1) // size

        user_objects = [
            User(
                id=user.id,
                supabase_id=user.supabase_id,
                email=user.email,
                username=user.username,
                full_name=user.full_name,
                bio=user.bio,
                avatar_url=user.avatar_url,
                role=user.role,
                is_active=user.is_active,
                is_verified=user.is_verified,
                email_verified=user.email_verified,
                created_at=user.created_at,
                updated_at=user.updated_at,
                last_login=user.last_login,
            )
            for user in users
        ]

        return PaginatedUsers(
            items=user_objects,
            total=total,
            page=page,
            size=size,
            pages=pages,
            has_next=page < pages,
            has_prev=page > 1,
        )

    @strawberry.field
    async def posts(
        self,
        info: strawberry.Info[GraphQLContext, None],
        page: int = 1,
        size: int = 10,
        status: Optional[PostStatusEnum] = None,
        author_id: Optional[str] = None,
        is_featured: Optional[bool] = None,
        search: Optional[str] = None,
    ) -> PaginatedPosts:
        """Get posts with pagination."""
        context = info.context
        post_repo = PostRepository(context.db)

        skip = (page - 1) * size
        filters = {}

        # Non-authenticated users can only see published posts
        if not context.current_user:
            filters["status"] = PostStatus.PUBLISHED
        elif status:
            filters["status"] = status.value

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
                order_by="created_at",
                order_desc=True,
            )
            total = await post_repo.count(filters)

        pages = (total + size - 1) // size

        post_objects = []
        for post in posts:
            # Load author if not already loaded
            if not hasattr(post, "author") or post.author is None:
                post = await post_repo.get_with_author(post.id)

            post_objects.append(
                Post(
                    id=post.id,
                    title=post.title,
                    slug=post.slug,
                    content=post.content,
                    excerpt=post.excerpt,
                    status=post.status,
                    is_featured=post.is_featured,
                    meta_title=post.meta_title,
                    meta_description=post.meta_description,
                    view_count=post.view_count,
                    like_count=post.like_count,
                    author_id=post.author_id,
                    author=User(
                        id=post.author.id,
                        supabase_id=post.author.supabase_id,
                        email=post.author.email,
                        username=post.author.username,
                        full_name=post.author.full_name,
                        bio=post.author.bio,
                        avatar_url=post.author.avatar_url,
                        role=post.author.role,
                        is_active=post.author.is_active,
                        is_verified=post.author.is_verified,
                        email_verified=post.author.email_verified,
                        created_at=post.author.created_at,
                        updated_at=post.author.updated_at,
                        last_login=post.author.last_login,
                    ),
                    created_at=post.created_at,
                    updated_at=post.updated_at,
                )
            )

        return PaginatedPosts(
            items=post_objects,
            total=total,
            page=page,
            size=size,
            pages=pages,
            has_next=page < pages,
            has_prev=page > 1,
        )

    @strawberry.field
    async def post(
        self, info: strawberry.Info[GraphQLContext, None], id: str
    ) -> Optional[Post]:
        """Get post by ID."""
        context = info.context
        post_repo = PostRepository(context.db)

        post = await post_repo.get_with_author(id)
        if not post:
            return None

        # Check if user can view this post
        if post.status != PostStatus.PUBLISHED and (
            not context.current_user
            or (
                context.current_user.id != post.author_id
                and not context.current_user.is_moderator
            )
        ):
            return None

        # Increment view count for published posts
        if post.status == PostStatus.PUBLISHED:
            await post_repo.increment_view_count(id)

        return Post(
            id=post.id,
            title=post.title,
            slug=post.slug,
            content=post.content,
            excerpt=post.excerpt,
            status=post.status,
            is_featured=post.is_featured,
            meta_title=post.meta_title,
            meta_description=post.meta_description,
            view_count=post.view_count,
            like_count=post.like_count,
            author_id=post.author_id,
            author=User(
                id=post.author.id,
                supabase_id=post.author.supabase_id,
                email=post.author.email,
                username=post.author.username,
                full_name=post.author.full_name,
                bio=post.author.bio,
                avatar_url=post.author.avatar_url,
                role=post.author.role,
                is_active=post.author.is_active,
                is_verified=post.author.is_verified,
                email_verified=post.author.email_verified,
                created_at=post.author.created_at,
                updated_at=post.author.updated_at,
                last_login=post.author.last_login,
            ),
            created_at=post.created_at,
            updated_at=post.updated_at,
        )


@strawberry.type
class Mutation:

    @strawberry.field
    async def update_profile(
        self, info: strawberry.Info[GraphQLContext, None], input: UserUpdateInput
    ) -> User:
        """Update current user profile."""
        context = info.context
        current_user = require_auth(context)

        user_repo = UserRepository(context.db)

        # Check username uniqueness if provided
        if input.username:
            existing_user = await user_repo.get_by_username(input.username)
            if existing_user and existing_user.id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Username already taken",
                )

        # Update user
        update_data = {}
        if input.username is not None:
            update_data["username"] = input.username
        if input.full_name is not None:
            update_data["full_name"] = input.full_name
        if input.bio is not None:
            update_data["bio"] = input.bio
        if input.avatar_url is not None:
            update_data["avatar_url"] = input.avatar_url

        updated_user = await user_repo.update(
            current_user.id, update_data, updated_by=current_user.id
        )

        return User(
            id=updated_user.id,
            supabase_id=updated_user.supabase_id,
            email=updated_user.email,
            username=updated_user.username,
            full_name=updated_user.full_name,
            bio=updated_user.bio,
            avatar_url=updated_user.avatar_url,
            role=updated_user.role,
            is_active=updated_user.is_active,
            is_verified=updated_user.is_verified,
            email_verified=updated_user.email_verified,
            created_at=updated_user.created_at,
            updated_at=updated_user.updated_at,
            last_login=updated_user.last_login,
        )

    @strawberry.field
    async def create_post(
        self, info: strawberry.Info[GraphQLContext, None], input: PostInput
    ) -> Post:
        """Create a new post."""
        context = info.context
        current_user = require_auth(context)

        post_repo = PostRepository(context.db)

        # Generate slug from title
        slug = post_repo.generate_slug(input.title)
        unique_slug = await post_repo.ensure_unique_slug(slug)

        # Create post
        post_dict = {
            "title": input.title,
            "content": input.content,
            "excerpt": input.excerpt,
            "status": input.status.value,
            "is_featured": input.is_featured,
            "meta_title": input.meta_title,
            "meta_description": input.meta_description,
            "slug": unique_slug,
            "author_id": current_user.id,
        }

        post = await post_repo.create(post_dict, created_by=current_user.id)
        post_with_author = await post_repo.get_with_author(post.id)

        return Post(
            id=post_with_author.id,
            title=post_with_author.title,
            slug=post_with_author.slug,
            content=post_with_author.content,
            excerpt=post_with_author.excerpt,
            status=post_with_author.status,
            is_featured=post_with_author.is_featured,
            meta_title=post_with_author.meta_title,
            meta_description=post_with_author.meta_description,
            view_count=post_with_author.view_count,
            like_count=post_with_author.like_count,
            author_id=post_with_author.author_id,
            author=User(
                id=post_with_author.author.id,
                supabase_id=post_with_author.author.supabase_id,
                email=post_with_author.author.email,
                username=post_with_author.author.username,
                full_name=post_with_author.author.full_name,
                bio=post_with_author.author.bio,
                avatar_url=post_with_author.author.avatar_url,
                role=post_with_author.author.role,
                is_active=post_with_author.author.is_active,
                is_verified=post_with_author.author.is_verified,
                email_verified=post_with_author.author.email_verified,
                created_at=post_with_author.author.created_at,
                updated_at=post_with_author.author.updated_at,
                last_login=post_with_author.author.last_login,
            ),
            created_at=post_with_author.created_at,
            updated_at=post_with_author.updated_at,
        )

    @strawberry.field
    async def like_post(
        self, info: strawberry.Info[GraphQLContext, None], post_id: str
    ) -> SuccessMessage:
        """Like a post."""
        context = info.context
        require_auth(context)

        post_repo = PostRepository(context.db)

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

        return SuccessMessage(message="Post liked successfully")
