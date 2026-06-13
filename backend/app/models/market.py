from pydantic import BaseModel, Field


class MarketTicker(BaseModel):
    symbol: str
    price: float = Field(gt=0)
    change_24h: float
    volume_24h: float = Field(ge=0)
    source: str = "mock"
    timestamp: int
