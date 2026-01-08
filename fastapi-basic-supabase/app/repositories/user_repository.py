from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from typing import Optional, List

from app.models.user import User, UserRole
from app.repositories.base_repository import BaseRepository


class UserRepository(BaseRepository[User]):
    """Repository for User model."""

    def __init__(self, db: AsyncSession):
        super().__init__(User, db)

    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        stmt = select(User).where(and_(User.email == email, User.is_deleted == False))
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username."""
        stmt = select(User).where(
            and_(User.username == username, User.is_deleted == False)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_supabase_id(self, supabase_id: str) -> Optional[User]:
        """Get user by Supabase ID."""
        stmt = select(User).where(
            and_(User.supabase_id == supabase_id, User.is_deleted == False)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def search_users(self, query: str, limit: int = 10) -> List[User]:
        """Search users by email, username, or full name."""
        search_term = f"%{query}%"
        stmt = (
            select(User)
            .where(
                and_(
                    User.is_deleted == False,
                    or_(
                        User.email.ilike(search_term),
                        User.username.ilike(search_term),
                        User.full_name.ilike(search_term),
                    ),
                )
            )
            .limit(limit)
        )

        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def get_by_role(self, role: UserRole) -> List[User]:
        """Get users by role."""
        stmt = select(User).where(and_(User.role == role, User.is_deleted == False))
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def get_active_users(self, limit: int = 100) -> List[User]:
        """Get active users."""
        stmt = (
            select(User)
            .where(and_(User.is_active == True, User.is_deleted == False))
            .limit(limit)
        )

        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def update_last_login(self, user_id: str) -> bool:
        """Update user's last login timestamp."""
        from datetime import datetime

        return await self.update(user_id, {"last_login": datetime.utcnow()})

    async def verify_user(self, user_id: str) -> bool:
        """Mark user as verified."""
        result = await self.update(user_id, {"is_verified": True})
        return result is not None

    async def deactivate_user(self, user_id: str) -> bool:
        """Deactivate user account."""
        result = await self.update(user_id, {"is_active": False})
        return result is not None
