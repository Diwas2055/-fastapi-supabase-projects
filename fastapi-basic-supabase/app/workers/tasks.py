import dramatiq
from dramatiq.brokers.redis import RedisBroker
from loguru import logger
from typing import Dict, Any, Optional, List
import asyncio
import httpx
import json
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.config import settings
from app.database import AsyncSessionLocal
from app.repositories.user_repository import UserRepository
from app.repositories.post_repository import PostRepository
from app.auth.supabase_auth import supabase_auth
from app.models.user import User, UserRole
from app.models.post import Post, PostStatus
from app.utils.cache import cache_manager

# Configure Dramatiq broker
redis_broker = RedisBroker(url=settings.redis_url)
dramatiq.set_broker(redis_broker)


def run_async(coro):
    """Helper to run async functions in sync context."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@dramatiq.actor
def process_webhook_event(
    event_type: str,
    table: str,
    record: Dict[str, Any],
    old_record: Optional[Dict[str, Any]] = None,
):
    """Process Supabase webhook events."""
    logger.info(f"Processing webhook event: {event_type} on {table}")

    async def _process():
        async with AsyncSessionLocal() as db:
            try:
                if table == "users":
                    await process_user_event(db, event_type, record, old_record)
                elif table == "posts":
                    await process_post_event(db, event_type, record, old_record)
                else:
                    logger.info(f"Unhandled table: {table}")

                await db.commit()

            except Exception as e:
                logger.error(f"Error processing webhook event: {e}")
                await db.rollback()
                raise

    run_async(_process())


async def process_user_event(
    db: AsyncSession,
    event_type: str,
    record: Dict[str, Any],
    old_record: Optional[Dict[str, Any]] = None,
):
    """Process user-related webhook events."""
    user_repo = UserRepository(db)

    if event_type == "INSERT":
        # User created - sync with Supabase auth
        logger.info(f"New user created: {record.get('email')}")

        # Update user metadata in Supabase
        if record.get("supabase_id"):
            await supabase_auth.update_user_metadata(
                record["supabase_id"],
                {
                    "role": record.get("role", "user"),
                    "username": record.get("username"),
                    "full_name": record.get("full_name"),
                },
            )

        # Send welcome email
        send_welcome_email.send(
            user_id=record.get("id"),
            email=record.get("email"),
            full_name=record.get("full_name"),
        )

        # Clear user cache
        await cache_manager.delete(f"user:{record.get('id')}")

    elif event_type == "UPDATE":
        # User updated
        logger.info(f"User updated: {record.get('email')}")

        # Check for role changes
        if old_record and old_record.get("role") != record.get("role"):
            logger.info(
                f"User role changed from {old_record.get('role')} to {record.get('role')}"
            )

            # Update Supabase metadata
            if record.get("supabase_id"):
                await supabase_auth.update_user_metadata(
                    record["supabase_id"], {"role": record.get("role")}
                )

            # Send role change notification
            send_role_change_notification.send(
                user_id=record.get("id"),
                old_role=old_record.get("role"),
                new_role=record.get("role"),
            )

        # Clear user cache
        await cache_manager.delete(f"user:{record.get('id')}")
        await cache_manager.delete(f"user:email:{record.get('email')}")

    elif event_type == "DELETE":
        # User deleted (soft delete)
        logger.info(f"User deleted: {record.get('email')}")

        # Deactivate user in Supabase if needed
        if record.get("supabase_id") and record.get("is_deleted"):
            # Note: In production, you might want to actually delete the Supabase user
            # await supabase_auth.delete_user(record['supabase_id'])
            pass

        # Clear all user-related cache
        await cache_manager.flush_pattern(f"user:{record.get('id')}*")
        await cache_manager.flush_pattern(f"user:email:{record.get('email')}*")


async def process_post_event(
    db: AsyncSession,
    event_type: str,
    record: Dict[str, Any],
    old_record: Optional[Dict[str, Any]] = None,
):
    """Process post-related webhook events."""
    post_repo = PostRepository(db)

    if event_type == "INSERT":
        # New post created
        logger.info(f"New post created: {record.get('title')}")

        # Send notification to subscribers if published
        if record.get("status") == "published":
            send_post_notification.send(
                post_id=record.get("id"), event_type="published"
            )

        # Update author's post count cache
        await cache_manager.delete(f"user:{record.get('author_id')}:post_count")

    elif event_type == "UPDATE":
        # Post updated
        logger.info(f"Post updated: {record.get('title')}")

        # Check if post was just published
        if (
            old_record
            and old_record.get("status") != "published"
            and record.get("status") == "published"
        ):

            logger.info(f"Post published: {record.get('title')}")

            # Send publication notification
            send_post_notification.send(
                post_id=record.get("id"), event_type="published"
            )

            # Update search index
            update_search_index.send(post_id=record.get("id"), action="index")

        # Clear post cache
        await cache_manager.delete(f"post:{record.get('id')}")
        await cache_manager.delete(f"post:slug:{record.get('slug')}")

    elif event_type == "DELETE":
        # Post deleted
        logger.info(f"Post deleted: {record.get('title')}")

        # Remove from search index
        update_search_index.send(post_id=record.get("id"), action="remove")

        # Clear all post-related cache
        await cache_manager.flush_pattern(f"post:{record.get('id')}*")
        await cache_manager.flush_pattern(f"post:slug:{record.get('slug')}*")

        # Update author's post count cache
        await cache_manager.delete(f"user:{record.get('author_id')}:post_count")


@dramatiq.actor
def send_welcome_email(user_id: str, email: str, full_name: Optional[str] = None):
    """Send welcome email to new users."""
    logger.info(f"Sending welcome email to: {email}")

    async def _send():
        try:
            # In a real application, you would integrate with an email service
            # like SendGrid, AWS SES, Mailgun, etc.

            email_content = {
                "to": email,
                "subject": f"Welcome to {settings.app_name}!",
                "html": f"""
                <h1>Welcome to {settings.app_name}!</h1>
                <p>Hi {full_name or email},</p>
                <p>Thank you for joining our platform. We're excited to have you on board!</p>
                <p>You can now:</p>
                <ul>
                    <li>Create and publish posts</li>
                    <li>Interact with other users</li>
                    <li>Explore our GraphQL API</li>
                </ul>
                <p>If you have any questions, feel free to reach out to our support team.</p>
                <p>Best regards,<br>The {settings.app_name} Team</p>
                """,
                "text": f"""
                Welcome to {settings.app_name}!
                
                Hi {full_name or email},
                
                Thank you for joining our platform. We're excited to have you on board!
                
                Best regards,
                The {settings.app_name} Team
                """,
            }

            # Simulate email sending (replace with actual email service)
            logger.info(f"Welcome email sent to {email}: {email_content['subject']}")

            # Store email in cache for testing/debugging
            await cache_manager.set(
                f"email:welcome:{user_id}", email_content, expire=timedelta(days=7)
            )

        except Exception as e:
            logger.error(f"Error sending welcome email to {email}: {e}")

    run_async(_send())


@dramatiq.actor
def send_role_change_notification(user_id: str, old_role: str, new_role: str):
    """Send notification when user role changes."""
    logger.info(
        f"Sending role change notification for user {user_id}: {old_role} -> {new_role}"
    )

    async def _send():
        try:
            async with AsyncSessionLocal() as db:
                user_repo = UserRepository(db)
                user = await user_repo.get(user_id)

                if not user:
                    logger.error(f"User not found: {user_id}")
                    return

                email_content = {
                    "to": user.email,
                    "subject": "Your account role has been updated",
                    "html": f"""
                    <h1>Account Role Updated</h1>
                    <p>Hi {user.full_name or user.email},</p>
                    <p>Your account role has been updated from <strong>{old_role}</strong> to <strong>{new_role}</strong>.</p>
                    <p>This change may affect your permissions and access to certain features.</p>
                    <p>If you have any questions about this change, please contact our support team.</p>
                    <p>Best regards,<br>The {settings.app_name} Team</p>
                    """,
                    "text": f"""
                    Account Role Updated
                    
                    Hi {user.full_name or user.email},
                    
                    Your account role has been updated from {old_role} to {new_role}.
                    
                    Best regards,
                    The {settings.app_name} Team
                    """,
                }

                logger.info(f"Role change notification sent to {user.email}")

                # Store email in cache
                await cache_manager.set(
                    f"email:role_change:{user_id}",
                    email_content,
                    expire=timedelta(days=7),
                )

        except Exception as e:
            logger.error(f"Error sending role change notification: {e}")

    run_async(_send())


@dramatiq.actor
def send_post_notification(post_id: str, event_type: str):
    """Send notification for post events."""
    logger.info(f"Sending post notification: {event_type} for post {post_id}")

    async def _send():
        try:
            async with AsyncSessionLocal() as db:
                post_repo = PostRepository(db)
                post = await post_repo.get_with_author(post_id)

                if not post:
                    logger.error(f"Post not found: {post_id}")
                    return

                # Get subscribers (in a real app, you'd have a subscribers table)
                subscribers = await get_post_subscribers(db, post.author_id)

                for subscriber_email in subscribers:
                    email_content = {
                        "to": subscriber_email,
                        "subject": f"New post published: {post.title}",
                        "html": f"""
                        <h1>{post.title}</h1>
                        <p>By: {post.author.full_name or post.author.email}</p>
                        <p>{post.excerpt or post.content[:200]}...</p>
                        <a href="http://localhost:8000/api/v1/posts/{post.id}">Read more</a>
                        <hr>
                        <p>You're receiving this because you subscribed to updates from {post.author.full_name or post.author.email}.</p>
                        """,
                        "text": f"""
                        {post.title}
                        
                        By: {post.author.full_name or post.author.email}
                        
                        {post.excerpt or post.content[:200]}...
                        
                        Read more: http://localhost:8000/api/v1/posts/{post.id}
                        """,
                    }

                    logger.info(f"Post notification sent to {subscriber_email}")

                # Store notification in cache
                await cache_manager.set(
                    f"notification:post:{post_id}:{event_type}",
                    {
                        "sent_at": datetime.utcnow().isoformat(),
                        "subscriber_count": len(subscribers),
                    },
                    expire=timedelta(days=30),
                )

        except Exception as e:
            logger.error(f"Error sending post notification: {e}")

    run_async(_send())


async def get_post_subscribers(db: AsyncSession, author_id: str) -> List[str]:
    """Get list of subscribers for an author's posts."""
    # In a real application, you would have a subscriptions table
    # For now, return a mock list
    return ["subscriber1@example.com", "subscriber2@example.com"]


@dramatiq.actor
def update_search_index(post_id: str, action: str):
    """Update search index for posts."""
    logger.info(f"Updating search index: {action} for post {post_id}")

    async def _update():
        try:
            async with AsyncSessionLocal() as db:
                post_repo = PostRepository(db)

                if action == "index":
                    post = await post_repo.get_with_author(post_id)
                    if post and post.status == PostStatus.PUBLISHED:
                        # In a real app, you'd integrate with Elasticsearch, Algolia, etc.
                        search_document = {
                            "id": post.id,
                            "title": post.title,
                            "content": post.content,
                            "excerpt": post.excerpt,
                            "author": post.author.full_name or post.author.email,
                            "created_at": post.created_at.isoformat(),
                            "slug": post.slug,
                        }

                        # Store in cache as mock search index
                        await cache_manager.set(
                            f"search:post:{post_id}",
                            search_document,
                            expire=timedelta(days=30),
                        )

                        logger.info(f"Post indexed for search: {post.title}")

                elif action == "remove":
                    # Remove from search index
                    await cache_manager.delete(f"search:post:{post_id}")
                    logger.info(f"Post removed from search index: {post_id}")

        except Exception as e:
            logger.error(f"Error updating search index: {e}")

    run_async(_update())


@dramatiq.actor
def cleanup_expired_tokens():
    """Clean up expired tokens from Redis."""
    logger.info("Cleaning up expired tokens")

    async def _cleanup():
        try:
            # Clean up blacklisted tokens (Redis handles expiration automatically)
            # But we can do additional cleanup here

            # Clean up old refresh tokens
            pattern = "refresh:*"
            keys = await cache_manager.redis_client.keys(pattern)

            expired_count = 0
            for key in keys:
                ttl = await cache_manager.get_ttl(key.decode())
                if ttl and ttl < 0:  # Expired but not cleaned up
                    await cache_manager.delete(key.decode())
                    expired_count += 1

            logger.info(f"Cleaned up {expired_count} expired tokens")

        except Exception as e:
            logger.error(f"Error cleaning up expired tokens: {e}")

    run_async(_cleanup())


@dramatiq.actor
def generate_analytics_report():
    """Generate analytics report."""
    logger.info("Generating analytics report")

    async def _generate():
        try:
            async with AsyncSessionLocal() as db:
                user_repo = UserRepository(db)
                post_repo = PostRepository(db)

                # Get statistics
                total_users = await user_repo.count()
                active_users = await user_repo.count({"is_active": True})
                verified_users = await user_repo.count({"is_verified": True})
                admin_users = await user_repo.count({"role": UserRole.ADMIN})

                total_posts = await post_repo.count()
                published_posts = await post_repo.count(
                    {"status": PostStatus.PUBLISHED}
                )
                draft_posts = await post_repo.count({"status": PostStatus.DRAFT})
                featured_posts = await post_repo.count({"is_featured": True})

                # Get top authors
                stmt = (
                    select(
                        User.id,
                        User.email,
                        User.full_name,
                        func.count(Post.id).label("post_count"),
                    )
                    .join(Post, User.id == Post.author_id)
                    .where(
                        Post.status == PostStatus.PUBLISHED,
                        Post.is_deleted == False,
                        User.is_deleted == False,
                    )
                    .group_by(User.id, User.email, User.full_name)
                    .order_by(func.count(Post.id).desc())
                    .limit(10)
                )

                result = await db.execute(stmt)
                top_authors = [
                    {
                        "id": row.id,
                        "email": row.email,
                        "full_name": row.full_name,
                        "post_count": row.post_count,
                    }
                    for row in result
                ]

                report = {
                    "generated_at": datetime.utcnow().isoformat(),
                    "users": {
                        "total": total_users,
                        "active": active_users,
                        "verified": verified_users,
                        "admins": admin_users,
                    },
                    "posts": {
                        "total": total_posts,
                        "published": published_posts,
                        "drafts": draft_posts,
                        "featured": featured_posts,
                    },
                    "top_authors": top_authors,
                }

                logger.info(f"Analytics report generated: {report}")

                # Store report in cache
                await cache_manager.set(
                    "analytics:latest_report", report, expire=timedelta(hours=24)
                )

                # Store historical report
                await cache_manager.set(
                    f"analytics:report:{datetime.utcnow().strftime('%Y-%m-%d')}",
                    report,
                    expire=timedelta(days=90),
                )

        except Exception as e:
            logger.error(f"Error generating analytics report: {e}")

    run_async(_generate())


@dramatiq.actor
def sync_with_supabase():
    """Sync local database with Supabase."""
    logger.info("Syncing with Supabase")

    async def _sync():
        try:
            async with AsyncSessionLocal() as db:
                user_repo = UserRepository(db)

                # Get all local users
                local_users = await user_repo.get_multi(limit=1000)

                for user in local_users:
                    # Check if user exists in Supabase
                    supabase_user = await supabase_auth.get_user_by_id(user.supabase_id)

                    if supabase_user:
                        # Update metadata if needed
                        current_metadata = supabase_user.get("user_metadata", {})

                        if (
                            current_metadata.get("role") != user.role.value
                            or current_metadata.get("username") != user.username
                            or current_metadata.get("full_name") != user.full_name
                        ):

                            await supabase_auth.update_user_metadata(
                                user.supabase_id,
                                {
                                    "role": user.role.value,
                                    "username": user.username,
                                    "full_name": user.full_name,
                                },
                            )
                            logger.info(
                                f"Updated Supabase metadata for user: {user.email}"
                            )
                    else:
                        logger.warning(f"User not found in Supabase: {user.email}")

                logger.info("Supabase sync completed")

        except Exception as e:
            logger.error(f"Error syncing with Supabase: {e}")

    run_async(_sync())


@dramatiq.actor
def backup_data():
    """Create data backup."""
    logger.info("Creating data backup")

    async def _backup():
        try:
            async with AsyncSessionLocal() as db:
                user_repo = UserRepository(db)
                post_repo = PostRepository(db)

                # Get all data
                users = await user_repo.get_multi(limit=10000)
                posts = await post_repo.get_multi(limit=10000)

                backup_data = {
                    "created_at": datetime.utcnow().isoformat(),
                    "users": [
                        {
                            "id": user.id,
                            "supabase_id": user.supabase_id,
                            "email": user.email,
                            "username": user.username,
                            "full_name": user.full_name,
                            "role": user.role.value,
                            "is_active": user.is_active,
                            "created_at": user.created_at.isoformat(),
                        }
                        for user in users
                    ],
                    "posts": [
                        {
                            "id": post.id,
                            "title": post.title,
                            "slug": post.slug,
                            "status": post.status.value,
                            "author_id": post.author_id,
                            "created_at": post.created_at.isoformat(),
                        }
                        for post in posts
                    ],
                }

                # Store backup in cache (in production, use cloud storage)
                backup_key = f"backup:{datetime.utcnow().strftime('%Y-%m-%d-%H-%M')}"
                await cache_manager.set(
                    backup_key, backup_data, expire=timedelta(days=30)
                )

                logger.info(f"Data backup created: {backup_key}")

        except Exception as e:
            logger.error(f"Error creating data backup: {e}")

    run_async(_backup())
