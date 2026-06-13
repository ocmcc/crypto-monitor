import asyncio
import random
import time
from collections.abc import AsyncIterator

from app.models.market import MarketTicker


class MarketDataService:
    def __init__(self) -> None:
        self._base_prices = {
            "BTC/USDT": 68400.0,
            "ETH/USDT": 3650.0,
            "SOL/USDT": 158.0,
            "BNB/USDT": 612.0,
            "XRP/USDT": 0.52,
            "DOGE/USDT": 0.14,
        }
        self._prices = dict(self._base_prices)

    def snapshot(self) -> list[MarketTicker]:
        return [self._next_tick(symbol) for symbol in self._prices]

    async def stream(self, interval_seconds: float = 1.0) -> AsyncIterator[list[MarketTicker]]:
        while True:
            yield self.snapshot()
            await asyncio.sleep(interval_seconds)

    def _next_tick(self, symbol: str) -> MarketTicker:
        current = self._prices[symbol]
        drift = random.uniform(-0.006, 0.006)
        next_price = max(current * (1 + drift), 0.0001)
        self._prices[symbol] = next_price
        base_price = self._base_prices[symbol]

        return MarketTicker(
            symbol=symbol,
            price=round(next_price, 8),
            change_24h=round(((next_price - base_price) / base_price) * 100, 4),
            volume_24h=round(random.uniform(8_000_000, 900_000_000), 2),
            timestamp=int(time.time() * 1000),
        )


market_data_service = MarketDataService()
