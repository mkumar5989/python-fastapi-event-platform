from redis.asyncio import Redis
from app.config import settings

redis = Redis.from_url(settings.redis_url, decode_responses=True)

async def mark_processed(event_id: str, consumer: str):
    await redis.set(f"processed:{consumer}:{event_id}", "1", ex=86400)

async def already_processed(event_id: str, consumer: str) -> bool:
    return await redis.exists(f"processed:{consumer}:{event_id}") == 1
