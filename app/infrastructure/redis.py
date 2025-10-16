from typing import Optional

from redis.asyncio import Redis, from_url

from app.core.config import get_settings

_redis_client: Optional[Redis] = None


async def get_redis_client() -> Redis:
    """Return a shared Redis client."""
    global _redis_client
    if _redis_client is None:
        settings = get_settings()
        _redis_client = from_url(settings.redis_url, decode_responses=True)
    return _redis_client


async def close_redis_client() -> None:
    """Close the Redis connection pool if it exists."""
    global _redis_client
    if _redis_client is not None:
        await _redis_client.close()
        _redis_client = None


__all__ = ["get_redis_client", "close_redis_client"]
