from typing import AsyncIterator

import config
from redis import asyncio as aioredis


async def get_session() -> AsyncIterator[aioredis.Redis]:
    session = aioredis.from_url(config.get_redis_url())
    yield session
    session.close()
    