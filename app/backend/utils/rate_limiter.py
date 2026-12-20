import random
from time import time
from typing import Annotated

from fastapi import Depends
from redis.asyncio import Redis

from app.backend.database.redis_database import get_redis


class RateLimiter:
    def __init__(self, redis: Redis):
        self._redis = redis

    async def is_limited(self, key_suffix: str, endpoint: str, max_requests: int, window_seconds: int) -> bool:
        key = f"rate_limiter:{endpoint}:{key_suffix}"   # redis key (endpoint:client)

        current_ms = time() * 1000
        window_start_ms = current_ms - window_seconds * 1000    # start of the window

        current_request = f"{current_ms}-{random.randint(0, 100_000)}"  # unique id

        async with self._redis.pipeline() as pipeline:
            pipeline.zremrangebyscore(key, 0, window_start_ms)  # delete old requests of current user
            pipeline.zcard(key)     # count requests in the window.
            pipeline.zadd(key, {current_request: current_ms})   # record this attempt
            pipeline.expire(key, window_seconds)    # if a user disappears, the records will be deleted automatically.

            result = await pipeline.execute()

        _, current_count, _, _ = result

        if current_count >= max_requests:
            return True

        return False


def get_rate_limiter(redis: Annotated[Redis, Depends(get_redis)]):
    return RateLimiter(redis)
