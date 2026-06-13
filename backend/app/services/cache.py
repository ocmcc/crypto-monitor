import json
from typing import Any

from redis.asyncio import Redis


class MarketCache:
    def __init__(self, redis: Redis | None) -> None:
        self._redis = redis

    async def set_snapshot(self, snapshot: list[dict[str, Any]]) -> None:
        if self._redis is None:
            return
        await self._redis.set("market:snapshot", json.dumps(snapshot), ex=15)

    async def get_snapshot(self) -> list[dict[str, Any]] | None:
        if self._redis is None:
            return None
        value = await self._redis.get("market:snapshot")
        if value is None:
            return None
        return json.loads(value)
