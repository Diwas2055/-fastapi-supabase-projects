from fastapi import APIRouter, Request, HTTPException, status, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
import hmac
import hashlib
import json
from loguru import logger

from app.database import get_db
from app.config import settings
from app.repositories.user_repository import UserRepository
from app.repositories.post_repository import PostRepository
from app.workers.tasks import process_webhook_event

router = APIRouter()


def verify_webhook_signature(payload: bytes, signature: str) -> bool:
    """Verify webhook signature from Supabase."""
    expected_signature = hmac.new(
        settings.webhook_secret.encode(), payload, hashlib.sha256
    ).hexdigest()

    # Remove 'sha256=' prefix if present
    if signature.startswith("sha256="):
        signature = signature[7:]

    return hmac.compare_digest(expected_signature, signature)


@router.post("/supabase")
async def supabase_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """Handle Supabase database webhooks."""

    # Get raw payload
    payload = await request.body()

    # Verify signature
    signature = request.headers.get("x-supabase-signature")
    if not signature or not verify_webhook_signature(payload, signature):
        logger.warning("Invalid webhook signature")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid signature"
        )

    try:
        # Parse webhook data
        webhook_data = json.loads(payload.decode())

        # Extract event information
        event_type = webhook_data.get("type")  # INSERT, UPDATE, DELETE
        table = webhook_data.get("table")
        record = webhook_data.get("record", {})
        old_record = webhook_data.get("old_record", {})

        logger.info(f"Received webhook: {event_type} on {table}")

        # Process webhook in background
        background_tasks.add_task(
            process_webhook_event,
            event_type=event_type,
            table=table,
            record=record,
            old_record=old_record,
        )

        return {"status": "received"}

    except json.JSONDecodeError:
        logger.error("Invalid JSON in webhook payload")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid JSON payload"
        )
    except Exception as e:
        logger.error(f"Webhook processing error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Webhook processing failed",
        )


@router.post("/auth")
async def auth_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """Handle Supabase auth webhooks."""

    # Get raw payload
    payload = await request.body()

    # Verify signature
    signature = request.headers.get("x-supabase-signature")
    if not signature or not verify_webhook_signature(payload, signature):
        logger.warning("Invalid auth webhook signature")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid signature"
        )

    try:
        # Parse webhook data
        webhook_data = json.loads(payload.decode())

        event_type = webhook_data.get("event")  # user.created, user.updated, etc.
        user_data = webhook_data.get("user", {})

        logger.info(f"Received auth webhook: {event_type}")

        # Handle different auth events
        if event_type == "user.created":
            await handle_user_created(user_data, db)
        elif event_type == "user.updated":
            await handle_user_updated(user_data, db)
        elif event_type == "user.deleted":
            await handle_user_deleted(user_data, db)

        return {"status": "processed"}

    except json.JSONDecodeError:
        logger.error("Invalid JSON in auth webhook payload")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid JSON payload"
        )
    except Exception as e:
        logger.error(f"Auth webhook processing error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Auth webhook processing failed",
        )


async def handle_user_created(user_data: dict, db: AsyncSession):
    """Handle user creation from auth webhook."""
    user_repo = UserRepository(db)

    # Check if user already exists
    existing_user = await user_repo.get_by_supabase_id(user_data.get("id"))
    if existing_user:
        logger.info(f"User {user_data.get('id')} already exists")
        return

    # Create user in local database
    user_dict = {
        "supabase_id": user_data.get("id"),
        "email": user_data.get("email"),
        "email_verified": user_data.get("email_confirmed", False),
        "username": user_data.get("user_metadata", {}).get("username"),
        "full_name": user_data.get("user_metadata", {}).get("full_name"),
        "role": user_data.get("user_metadata", {}).get("role", "user"),
    }

    await user_repo.create(user_dict)
    logger.info(f"Created user {user_data.get('id')} from auth webhook")


async def handle_user_updated(user_data: dict, db: AsyncSession):
    """Handle user update from auth webhook."""
    user_repo = UserRepository(db)

    # Get existing user
    user = await user_repo.get_by_supabase_id(user_data.get("id"))
    if not user:
        logger.warning(f"User {user_data.get('id')} not found for update")
        return

    # Update user data
    update_dict = {
        "email": user_data.get("email"),
        "email_verified": user_data.get("email_confirmed", False),
    }

    # Update metadata if present
    metadata = user_data.get("user_metadata", {})
    if metadata.get("username"):
        update_dict["username"] = metadata["username"]
    if metadata.get("full_name"):
        update_dict["full_name"] = metadata["full_name"]

    await user_repo.update(user.id, update_dict)
    logger.info(f"Updated user {user_data.get('id')} from auth webhook")


async def handle_user_deleted(user_data: dict, db: AsyncSession):
    """Handle user deletion from auth webhook."""
    user_repo = UserRepository(db)

    # Get existing user
    user = await user_repo.get_by_supabase_id(user_data.get("id"))
    if not user:
        logger.warning(f"User {user_data.get('id')} not found for deletion")
        return

    # Soft delete user
    await user_repo.delete(user.id, soft_delete=True)
    logger.info(f"Deleted user {user_data.get('id')} from auth webhook")
