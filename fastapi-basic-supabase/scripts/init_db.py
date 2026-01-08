#!/usr/bin/env python3
"""
Database initialization script.
Creates tables and optionally seeds with sample data.
"""

import asyncio
import sys
from pathlib import Path

# Add the project root to the path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from app.database import init_db, AsyncSessionLocal
from app.repositories.user_repository import UserRepository
from app.repositories.post_repository import PostRepository
from app.models.user import UserRole
from app.models.post import PostStatus
from loguru import logger


async def create_sample_data():
    """Create sample data for development."""
    async with AsyncSessionLocal() as db:
        user_repo = UserRepository(db)
        post_repo = PostRepository(db)

        # Create admin user
        admin_data = {
            "supabase_id": "admin-123",
            "email": "admin@example.com",
            "username": "admin",
            "full_name": "Admin User",
            "role": UserRole.ADMIN,
            "is_active": True,
            "is_verified": True,
            "email_verified": True,
        }

        existing_admin = await user_repo.get_by_email(admin_data["email"])
        if not existing_admin:
            admin_user = await user_repo.create(admin_data)
            logger.info(f"Created admin user: {admin_user.email}")
        else:
            admin_user = existing_admin
            logger.info("Admin user already exists")

        # Create regular user
        user_data = {
            "supabase_id": "user-123",
            "email": "user@example.com",
            "username": "testuser",
            "full_name": "Test User",
            "role": UserRole.USER,
            "is_active": True,
            "is_verified": True,
            "email_verified": True,
        }

        existing_user = await user_repo.get_by_email(user_data["email"])
        if not existing_user:
            regular_user = await user_repo.create(user_data)
            logger.info(f"Created regular user: {regular_user.email}")
        else:
            regular_user = existing_user
            logger.info("Regular user already exists")

        # Create sample posts
        posts_data = [
            {
                "title": "Welcome to FastAPI with Supabase",
                "content": "This is a comprehensive FastAPI application with full Supabase integration. It includes authentication, database operations, GraphQL, realtime features, and more.",
                "excerpt": "A comprehensive FastAPI application with full Supabase integration.",
                "status": PostStatus.PUBLISHED,
                "is_featured": True,
                "author_id": admin_user.id,
                "slug": "welcome-to-fastapi-with-supabase",
            },
            {
                "title": "Getting Started with GraphQL",
                "content": "Learn how to use GraphQL with this FastAPI application. This post covers queries, mutations, and subscriptions.",
                "excerpt": "Learn how to use GraphQL with this FastAPI application.",
                "status": PostStatus.PUBLISHED,
                "is_featured": False,
                "author_id": regular_user.id,
                "slug": "getting-started-with-graphql",
            },
            {
                "title": "Draft Post Example",
                "content": "This is a draft post that demonstrates the draft functionality.",
                "excerpt": "A draft post example.",
                "status": PostStatus.DRAFT,
                "is_featured": False,
                "author_id": regular_user.id,
                "slug": "draft-post-example",
            },
        ]

        for post_data in posts_data:
            existing_post = await post_repo.get_by_slug(post_data["slug"])
            if not existing_post:
                post = await post_repo.create(
                    post_data, created_by=post_data["author_id"]
                )
                logger.info(f"Created post: {post.title}")
            else:
                logger.info(f"Post already exists: {post_data['title']}")


async def main():
    """Main initialization function."""
    logger.info("Initializing database...")

    # Initialize database tables
    await init_db()
    logger.info("Database tables created")

    # Create sample data
    if len(sys.argv) > 1 and sys.argv[1] == "--with-data":
        logger.info("Creating sample data...")
        await create_sample_data()
        logger.info("Sample data created")

    logger.info("Database initialization complete!")


if __name__ == "__main__":
    asyncio.run(main())
