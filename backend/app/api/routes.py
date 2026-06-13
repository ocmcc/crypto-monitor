from fastapi import APIRouter, Request, WebSocket, WebSocketDisconnect

from app.models.market import MarketTicker
from app.services.cache import MarketCache
from app.services.market_data import market_data_service

router = APIRouter()


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/api/markets", response_model=list[MarketTicker])
async def markets(request: Request) -> list[MarketTicker]:
    cache = MarketCache(getattr(request.app.state, "redis", None))
    cached = await cache.get_snapshot()
    if cached is not None:
        return [MarketTicker.model_validate(item) for item in cached]

    snapshot = market_data_service.snapshot()
    await cache.set_snapshot([ticker.model_dump() for ticker in snapshot])
    return snapshot


@router.websocket("/ws/markets")
async def market_stream(websocket: WebSocket) -> None:
    await websocket.accept()
    try:
        async for snapshot in market_data_service.stream():
            await websocket.send_json([ticker.model_dump() for ticker in snapshot])
    except WebSocketDisconnect:
        return
