#!/usr/bin/env python3
"""
Local development setup script.
Sets up Supabase local development environment and initializes the database.
"""

import asyncio
import subprocess
import sys
from pathlib import Path
import time
import httpx

# Add the project root to the path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from app.config import settings
from app.database import AsyncSessionLocal
from app.repositories.user_repository import UserRepository
from app.repositories.post_repository import PostRepository
from app.models.user import UserRole
from app.models.post import PostStatus
from loguru import logger


def run_command(command, cwd=None):
    """Run a shell command and return the result."""
    try:
        result = subprocess.run(
            command, shell=True, check=True, capture_output=True, text=True, cwd=cwd
        )
        print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {command}")
        print(f"Error output: {e.stderr}")
        return False


def check_requirements():
    """Check if required tools are installed."""
    logger.info("Checking requirements...")

    # Check if Docker is installed
    if not run_command("docker --version"):
        logger.error("Docker is not installed. Please install Docker first.")
        return False

    # Check if Docker Compose is installed
    if not run_command("docker-compose --version"):
        logger.error(
            "Docker Compose is not installed. Please install Docker Compose first."
        )
        return False

    logger.info("All requirements satisfied!")
    return True


def setup_environment():
    """Set up environment file."""
    logger.info("Setting up environment...")

    env_file = Path(".env")
    env_example = Path(".env.example")

    if not env_file.exists():
        if env_example.exists():
            # Copy .env.example to .env
            with open(env_example, "r") as src, open(env_file, "w") as dst:
                dst.write(src.read())
            logger.info("Created .env file from .env.example")
        else:
            logger.error(".env.example file not found!")
            return False
    else:
        logger.info(".env file already exists")

    return True


def start_supabase():
    """Start Supabase local development environment."""
    logger.info("Starting Supabase local development environment...")

    # Start Docker Compose services
    if not run_command(
        "docker-compose up -d supabase-db supabase-kong supabase-auth supabase-rest supabase-realtime supabase-storage supabase-imgproxy supabase-inbucket redis"
    ):
        logger.error("Failed to start Supabase services")
        return False

    # Wait for services to be ready
    logger.info("Waiting for services to be ready...")
    time.sleep(30)

    # Check if Supabase API is accessible
    max_retries = 10
    for i in range(max_retries):
        try:
            response = httpx.get("http://localhost:54321/rest/v1/", timeout=5.0)
            if response.status_code == 200:
                logger.info("Supabase API is ready!")
                break
        except Exception as e:
            logger.info(f"Waiting for Supabase API... (attempt {i+1}/{max_retries})")
            time.sleep(5)
    else:
        logger.error("Supabase API is not responding")
        return False

    return True


async def setup_database():
    """Set up database with initial data."""
    logger.info("Setting up database...")

    try:
        async with AsyncSessionLocal() as db:
            user_repo = UserRepository(db)
            post_repo = PostRepository(db)

            # Create admin user
            admin_data = {
                "supabase_id": "00000000-0000-0000-0000-000000000001",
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
                "supabase_id": "00000000-0000-0000-0000-000000000002",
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

            # Create moderator user
            moderator_data = {
                "supabase_id": "00000000-0000-0000-0000-000000000003",
                "email": "moderator@example.com",
                "username": "moderator",
                "full_name": "Moderator User",
                "role": UserRole.MODERATOR,
                "is_active": True,
                "is_verified": True,
                "email_verified": True,
            }

            existing_moderator = await user_repo.get_by_email(moderator_data["email"])
            if not existing_moderator:
                moderator_user = await user_repo.create(moderator_data)
                logger.info(f"Created moderator user: {moderator_user.email}")
            else:
                moderator_user = existing_moderator
                logger.info("Moderator user already exists")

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
                    "title": "Advanced Authentication Features",
                    "content": "Explore the advanced authentication features including magic links, role-based access control, and JWT token management.",
                    "excerpt": "Explore advanced authentication features.",
                    "status": PostStatus.PUBLISHED,
                    "is_featured": True,
                    "author_id": moderator_user.id,
                    "slug": "advanced-authentication-features",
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

            await db.commit()
            logger.info("Database setup completed!")

    except Exception as e:
        logger.error(f"Error setting up database: {e}")
        return False

    return True


def start_application():
    """Start the FastAPI application and worker."""
    logger.info("Starting FastAPI application and worker...")

    # Start the application and worker
    if not run_command("docker-compose up -d app worker"):
        logger.error("Failed to start application services")
        return False

    logger.info("Application started successfully!")
    return True


def show_info():
    """Show information about the running services."""
    logger.info("🎉 Local development environment is ready!")
    print("\n" + "=" * 60)
    print("📋 SERVICE INFORMATION")
    print("=" * 60)
    print("🚀 FastAPI Application:     http://localhost:8000")
    print("📚 API Documentation:       http://localhost:8000/docs")
    print("🔍 GraphQL Playground:      http://localhost:8000/graphql")
    print("🏥 Health Check:            http://localhost:8000/api/v1/health")
    print("\n🔧 SUPABASE SERVICES")
    print("-" * 60)
    print("🌐 Supabase API:            http://localhost:54321")
    print("🗄️  Database:                localhost:54322")
    print("📧 Email Testing (Inbucket): http://localhost:54324")
    print("📊 Redis:                   localhost:6379")
    print("\n🔑 TEST ACCOUNTS")
    print("-" * 60)
    print("👑 Admin:      admin@example.com")
    print("👤 User:       user@example.com")
    print("🛡️  Moderator:  moderator@example.com")
    print("\n🔐 SUPABASE KEYS")
    print("-" * 60)
    print(
        "🔓 Anon Key:    eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6ImFub24iLCJleHAiOjE5ODM4MTI5OTZ9.CRXP1A7WOeoJeXxjNni43kdQwgnWNReilDMblYTn_I0"
    )
    print(
        "🔒 Service Key: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImV4cCI6MTk4MzgxMjk5Nn0.EGIM96RAZx35lJzdJsyH-qQwv8Hdp7fsn3W0YpN81IU"
    )
    print("\n💡 USEFUL COMMANDS")
    print("-" * 60)
    print("🔄 Restart services:        docker-compose restart")
    print("📋 View logs:               docker-compose logs -f")
    print("🛑 Stop services:           docker-compose down")
    print("🧹 Clean up:                docker-compose down -v")
    print("=" * 60)


async def main():
    """Main setup function."""
    logger.info("🚀 Setting up FastAPI + Supabase local development environment...")

    # Check requirements
    if not check_requirements():
        sys.exit(1)

    # Setup environment
    if not setup_environment():
        sys.exit(1)

    # Start Supabase services
    if not start_supabase():
        sys.exit(1)

    # Setup database
    if not await setup_database():
        sys.exit(1)

    # Start application
    if not start_application():
        sys.exit(1)

    # Show information
    show_info()


if __name__ == "__main__":
    asyncio.run(main())
