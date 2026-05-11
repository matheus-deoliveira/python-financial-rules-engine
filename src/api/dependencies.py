import logging
import os
from contextlib import asynccontextmanager

from redis.asyncio import Redis
from fastapi import FastAPI, Depends

from src.infrastructure.redis_cache import RedisIdempotencyService

logger = logging.getLogger(__name__)

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# Instância global
redis_client = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global redis_client
    redis_client = Redis.from_url(REDIS_URL, decode_responses=True)
    yield
    await redis_client.close()

def get_redis_client() -> Redis:
    return redis_client

def get_idempotency_service(redis: Redis = Depends(get_redis_client)) -> RedisIdempotencyService:
    return RedisIdempotencyService(redis)
