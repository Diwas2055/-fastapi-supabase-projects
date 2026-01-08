from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from passlib.context import CryptContext
import redis.asyncio as redis

from app.config import settings


class JWTHandler:
    def __init__(self):
        self.secret_key = settings.secret_key
        self.algorithm = settings.algorithm
        self.access_token_expire_minutes = settings.access_token_expire_minutes
        self.refresh_token_expire_days = settings.refresh_token_expire_days
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        self.redis_client = redis.from_url(settings.redis_url)

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash."""
        return self.pwd_context.verify(plain_password, hashed_password)

    def get_password_hash(self, password: str) -> str:
        """Hash a password."""
        return self.pwd_context.hash(password)

    def create_access_token(self, data: Dict[str, Any]) -> str:
        """Create an access token."""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        to_encode.update({"exp": expire, "type": "access"})
        return jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)

    def create_refresh_token(self, data: Dict[str, Any]) -> str:
        """Create a refresh token."""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(days=self.refresh_token_expire_days)
        to_encode.update({"exp": expire, "type": "refresh"})
        return jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)

    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Verify and decode a JWT token."""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except JWTError:
            return None

    async def blacklist_token(
        self, token: str, expire_time: Optional[int] = None
    ) -> None:
        """Add token to blacklist."""
        if expire_time is None:
            expire_time = self.access_token_expire_minutes * 60
        await self.redis_client.setex(f"blacklist:{token}", expire_time, "1")

    async def is_token_blacklisted(self, token: str) -> bool:
        """Check if token is blacklisted."""
        result = await self.redis_client.get(f"blacklist:{token}")
        return result is not None

    async def store_refresh_token(self, user_id: str, token: str) -> None:
        """Store refresh token for user."""
        expire_time = self.refresh_token_expire_days * 24 * 60 * 60
        await self.redis_client.setex(f"refresh:{user_id}", expire_time, token)

    async def get_refresh_token(self, user_id: str) -> Optional[str]:
        """Get stored refresh token for user."""
        token = await self.redis_client.get(f"refresh:{user_id}")
        return token.decode() if token else None

    async def revoke_refresh_token(self, user_id: str) -> None:
        """Revoke refresh token for user."""
        await self.redis_client.delete(f"refresh:{user_id}")


jwt_handler = JWTHandler()
