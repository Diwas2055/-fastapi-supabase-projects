from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from app.database import get_db
from app.schemas.user import (
    UserCreate,
    UserLogin,
    TokenResponse,
    MagicLinkRequest,
    TokenRefresh,
    PasswordReset,
    PasswordResetConfirm,
)
from app.schemas.common import SuccessResponse
from app.repositories.user_repository import UserRepository
from app.auth.supabase_auth import supabase_auth
from app.auth.jwt_handler import jwt_handler
from app.auth.dependencies import get_current_user
from app.models.user import User

router = APIRouter()


@router.post("/register", response_model=TokenResponse)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    """Register a new user."""
    user_repo = UserRepository(db)

    # Check if user already exists
    existing_user = await user_repo.get_by_email(user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered"
        )

    # Create user in Supabase
    supabase_user = await supabase_auth.create_user(
        email=user_data.email,
        password=user_data.password,
        metadata={
            "role": user_data.role.value,
            "username": user_data.username,
            "full_name": user_data.full_name,
        },
    )

    if not supabase_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Failed to create user"
        )

    # Create user in local database
    user_dict = user_data.model_dump(exclude={"password"})
    user_dict["supabase_id"] = supabase_user["id"]
    user_dict["email_verified"] = supabase_user.get("email_confirmed", False)

    db_user = await user_repo.create(user_dict)

    # Send welcome email (background task)
    from app.workers.tasks import send_welcome_email

    send_welcome_email.send(
        user_id=db_user.id, email=db_user.email, full_name=db_user.full_name
    )

    # Generate tokens
    token_data = {"sub": supabase_user["id"], "email": user_data.email}
    access_token = jwt_handler.create_access_token(token_data)
    refresh_token = jwt_handler.create_refresh_token(token_data)

    # Store refresh token
    await jwt_handler.store_refresh_token(db_user.id, refresh_token)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=jwt_handler.access_token_expire_minutes * 60,
        user=db_user,
    )


@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin, db: AsyncSession = Depends(get_db)):
    """Login with email and password."""
    user_repo = UserRepository(db)

    # Get user from database
    db_user = await user_repo.get_by_email(credentials.email)
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
        )

    # Authenticate with Supabase
    try:
        response = supabase_auth.client.auth.sign_in_with_password(
            {"email": credentials.email, "password": credentials.password}
        )

        if not response.user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
            )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
        )

    # Update last login
    await user_repo.update_last_login(db_user.id)

    # Generate tokens
    token_data = {"sub": db_user.supabase_id, "email": db_user.email}
    access_token = jwt_handler.create_access_token(token_data)
    refresh_token = jwt_handler.create_refresh_token(token_data)

    # Store refresh token
    await jwt_handler.store_refresh_token(db_user.id, refresh_token)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=jwt_handler.access_token_expire_minutes * 60,
        user=db_user,
    )


@router.post("/magic-link", response_model=SuccessResponse)
async def send_magic_link(request: MagicLinkRequest):
    """Send magic link for passwordless authentication."""
    result = await supabase_auth.send_magic_link(
        email=request.email, redirect_to=request.redirect_to
    )

    if not result["success"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=result["error"]
        )

    return SuccessResponse(message="Magic link sent successfully")


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(token_data: TokenRefresh, db: AsyncSession = Depends(get_db)):
    """Refresh access token."""
    # Verify refresh token
    payload = jwt_handler.verify_token(token_data.refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token"
        )

    user_repo = UserRepository(db)
    user_id = payload.get("sub")

    # Get user
    db_user = await user_repo.get_by_supabase_id(user_id)
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found"
        )

    # Check stored refresh token
    stored_token = await jwt_handler.get_refresh_token(db_user.id)
    if stored_token != token_data.refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token"
        )

    # Generate new tokens
    token_payload = {"sub": db_user.supabase_id, "email": db_user.email}
    new_access_token = jwt_handler.create_access_token(token_payload)
    new_refresh_token = jwt_handler.create_refresh_token(token_payload)

    # Store new refresh token
    await jwt_handler.store_refresh_token(db_user.id, new_refresh_token)

    return TokenResponse(
        access_token=new_access_token,
        refresh_token=new_refresh_token,
        expires_in=jwt_handler.access_token_expire_minutes * 60,
        user=db_user,
    )


@router.post("/logout", response_model=SuccessResponse)
async def logout(current_user: User = Depends(get_current_user)):
    """Logout user and blacklist tokens."""
    # Revoke refresh token
    await jwt_handler.revoke_refresh_token(current_user.id)

    return SuccessResponse(message="Logged out successfully")


@router.post("/password-reset", response_model=SuccessResponse)
async def request_password_reset(request: PasswordReset):
    """Request password reset."""
    try:
        supabase_auth.client.auth.reset_password_email(request.email)
        return SuccessResponse(message="Password reset email sent")
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to send password reset email",
        )
