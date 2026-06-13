from collections.abc import AsyncIterator

import asyncpg
from redis.asyncio import Redis

from app.core.config import get_settings


async def create_postgres_pool() -> asyncpg.Pool:
    settings = get_settings()
    return await asyncpg.create_pool(settings.database_url, min_size=1, max_size=5)


async def create_redis_client() -> Redis:
    settings = get_settings()
    return Redis.from_url(settings.redis_url, decode_responses=True)


async def close_pool(pool: asyncpg.Pool | None) -> None:
    if pool is not None:
        await pool.close()


async def close_redis(redis: Redis | None) -> None:
    if redis is not None:
        await redis.aclose()


async def iter_pool(pool: asyncpg.Pool) -> AsyncIterator[asyncpg.Connection]:
    async with pool.acquire() as connection:
        yield connection
