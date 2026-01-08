from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from dataclasses import dataclass

from app.database import AsyncSessionLocal
from app.models.user import User
from app.auth.supabase_auth import supabase_auth
from app.repositories.user_repository import UserRepository


@dataclass
class GraphQLContext:
    """GraphQL context containing request info and dependencies."""

    request: Request
    db: AsyncSession
    current_user: Optional[User] = None


async def get_context(request: Request) -> GraphQLContext:
    """Create GraphQL context with authentication."""
    db = AsyncSessionLocal()
    current_user = None

    try:
        # Extract token from Authorization header
        authorization = request.headers.get("Authorization")
        if authorization and authorization.startswith("Bearer "):
            token = authorization.split(" ")[1]

            # Verify token
            payload = await supabase_auth.verify_supabase_token(token)
            if payload:
                user_id = payload.get("sub")
                if user_id:
                    user_repo = UserRepository(db)
                    current_user = await user_repo.get_by_supabase_id(user_id)

        return GraphQLContext(request=request, db=db, current_user=current_user)
    except Exception:
        # If there's any error, return context without user
        return GraphQLContext(request=request, db=db, current_user=None)
