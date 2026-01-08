from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.database import get_db
from app.schemas.user import UserResponse, UserUpdate
from app.schemas.common import PaginatedResponse
from app.repositories.user_repository import UserRepository
from app.auth.dependencies import (
    get_current_user,
    get_current_active_user,
    require_roles,
)
from app.models.user import User, UserRole

router = APIRouter()


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    current_user: User = Depends(get_current_active_user),
):
    """Get current user profile."""
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_current_user_profile(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Update current user profile."""
    user_repo = UserRepository(db)

    # Check username uniqueness if provided
    if user_update.username:
        existing_user = await user_repo.get_by_username(user_update.username)
        if existing_user and existing_user.id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Username already taken"
            )

    # Update user
    update_data = user_update.model_dump(exclude_unset=True)
    updated_user = await user_repo.update(
        current_user.id, update_data, updated_by=current_user.id
    )

    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    return updated_user


@router.get("/", response_model=PaginatedResponse[UserResponse])
@require_roles([UserRole.ADMIN, UserRole.MODERATOR])
async def get_users(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    search: Optional[str] = Query(None),
    role: Optional[UserRole] = Query(None),
    is_active: Optional[bool] = Query(None),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Get users with pagination and filtering (Admin/Moderator only)."""
    user_repo = UserRepository(db)

    skip = (page - 1) * size
    filters = {}

    if role:
        filters["role"] = role
    if is_active is not None:
        filters["is_active"] = is_active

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

    return PaginatedResponse(
        items=users,
        total=total,
        page=page,
        size=size,
        pages=pages,
        has_next=page < pages,
        has_prev=page > 1,
    )


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Get user by ID."""
    user_repo = UserRepository(db)

    # Users can only view their own profile unless they're admin/moderator
    if user_id != current_user.id and not current_user.is_moderator:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions"
        )

    user = await user_repo.get(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    return user


@router.put("/{user_id}", response_model=UserResponse)
@require_roles([UserRole.ADMIN])
async def update_user(
    user_id: str,
    user_update: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Update user (Admin only)."""
    user_repo = UserRepository(db)

    # Check if user exists
    user = await user_repo.get(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    # Check username uniqueness if provided
    if user_update.username:
        existing_user = await user_repo.get_by_username(user_update.username)
        if existing_user and existing_user.id != user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Username already taken"
            )

    # Update user
    update_data = user_update.model_dump(exclude_unset=True)
    updated_user = await user_repo.update(
        user_id, update_data, updated_by=current_user.id
    )

    return updated_user


@router.delete("/{user_id}")
@require_roles([UserRole.ADMIN])
async def delete_user(
    user_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete user (Admin only)."""
    user_repo = UserRepository(db)

    # Prevent self-deletion
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account",
        )

    # Check if user exists
    user = await user_repo.get(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    # Soft delete user
    success = await user_repo.delete(user_id, soft_delete=True)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Failed to delete user"
        )

    return {"message": "User deleted successfully"}


@router.post("/{user_id}/verify")
@require_roles([UserRole.ADMIN])
async def verify_user(
    user_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Verify user account (Admin only)."""
    user_repo = UserRepository(db)

    success = await user_repo.verify_user(user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    return {"message": "User verified successfully"}


@router.post("/{user_id}/deactivate")
@require_roles([UserRole.ADMIN])
async def deactivate_user(
    user_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Deactivate user account (Admin only)."""
    user_repo = UserRepository(db)

    # Prevent self-deactivation
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot deactivate your own account",
        )

    success = await user_repo.deactivate_user(user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    return {"message": "User deactivated successfully"}
