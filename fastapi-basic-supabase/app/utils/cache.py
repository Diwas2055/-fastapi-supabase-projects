import redis.asyncio as redis
import json
import pickle
from typing import Any, Optional, Union
from datetime import timedelta

from app.config import settings


class CacheManager:
    """Redis-based cache manager."""

    def __init__(self):
        self.redis_client = redis.from_url(settings.redis_url)

    async def get(self, key: str, use_json: bool = True) -> Optional[Any]:
        """Get value from cache."""
        try:
            value = await self.redis_client.get(key)
            if value is None:
                return None

            if use_json:
                return json.loads(value.decode())
            else:
                return pickle.loads(value)
        except Exception:
            return None

    async def set(
        self,
        key: str,
        value: Any,
        expire: Optional[Union[int, timedelta]] = None,
        use_json: bool = True,
    ) -> bool:
        """Set value in cache."""
        try:
            if use_json:
                serialized_value = json.dumps(value, default=str)
            else:
                serialized_value = pickle.dumps(value)

            if expire:
                if isinstance(expire, timedelta):
                    expire = int(expire.total_seconds())
                await self.redis_client.setex(key, expire, serialized_value)
            else:
                await self.redis_client.set(key, serialized_value)

            return True
        except Exception:
            return False

    async def delete(self, key: str) -> bool:
        """Delete key from cache."""
        try:
            result = await self.redis_client.delete(key)
            return result > 0
        except Exception:
            return False

    async def exists(self, key: str) -> bool:
        """Check if key exists in cache."""
        try:
            result = await self.redis_client.exists(key)
            return result > 0
        except Exception:
            return False

    async def increment(self, key: str, amount: int = 1) -> Optional[int]:
        """Increment a numeric value in cache."""
        try:
            return await self.redis_client.incrby(key, amount)
        except Exception:
            return None

    async def expire(self, key: str, seconds: int) -> bool:
        """Set expiration for a key."""
        try:
            result = await self.redis_client.expire(key, seconds)
            return result
        except Exception:
            return False

    async def get_ttl(self, key: str) -> Optional[int]:
        """Get time to live for a key."""
        try:
            return await self.redis_client.ttl(key)
        except Exception:
            return None

    async def flush_pattern(self, pattern: str) -> int:
        """Delete all keys matching a pattern."""
        try:
            keys = await self.redis_client.keys(pattern)
            if keys:
                return await self.redis_client.delete(*keys)
            return 0
        except Exception:
            return 0

    def cache_key(self, *args) -> str:
        """Generate cache key from arguments."""
        return ":".join(str(arg) for arg in args)


# Global cache manager instance
cache_manager = CacheManager()
