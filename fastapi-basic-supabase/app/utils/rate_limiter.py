import redis.asyncio as redis
import time
from typing import Optional
from fastapi import HTTPException, status

from app.config import settings


class RateLimiter:
    """Redis-based rate limiter."""

    def __init__(self):
        self.redis_client = redis.from_url(settings.redis_url)
        self.default_limit = settings.rate_limit_per_minute

    async def is_allowed(
        self, key: str, limit: Optional[int] = None, window: int = 60
    ) -> bool:
        """Check if request is allowed within rate limit."""
        if limit is None:
            limit = self.default_limit

        current_time = int(time.time())
        window_start = current_time - window

        # Use sliding window log approach
        pipe = self.redis_client.pipeline()

        # Remove old entries
        pipe.zremrangebyscore(key, 0, window_start)

        # Count current requests
        pipe.zcard(key)

        # Add current request
        pipe.zadd(key, {str(current_time): current_time})

        # Set expiration
        pipe.expire(key, window)

        results = await pipe.execute()
        current_requests = results[1]

        return current_requests < limit

    async def check_rate_limit(
        self, key: str, limit: Optional[int] = None, window: int = 60
    ) -> None:
        """Check rate limit and raise exception if exceeded."""
        if not await self.is_allowed(key, limit, window):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded",
            )

    async def get_remaining_requests(
        self, key: str, limit: Optional[int] = None, window: int = 60
    ) -> int:
        """Get remaining requests in current window."""
        if limit is None:
            limit = self.default_limit

        current_time = int(time.time())
        window_start = current_time - window

        # Count current requests
        current_requests = await self.redis_client.zcount(
            key, window_start, current_time
        )

        return max(0, limit - current_requests)


# Global rate limiter instance
rate_limiter = RateLimiter()
