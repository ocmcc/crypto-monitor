from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.core.config import get_settings
from app.db import close_pool, close_redis, create_postgres_pool, create_redis_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.postgres = None
    app.state.redis = None

    try:
        app.state.postgres = await create_postgres_pool()
    except Exception as exc:
        app.state.postgres_error = str(exc)

    try:
        app.state.redis = await create_redis_client()
        await app.state.redis.ping()
    except Exception as exc:
        app.state.redis = None
        app.state.redis_error = str(exc)

    yield

    await close_pool(app.state.postgres)
    await close_redis(app.state.redis)


settings = get_settings()
app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
