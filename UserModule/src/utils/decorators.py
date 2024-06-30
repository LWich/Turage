from functools import wraps

from fastapi import Request

from storage.db import get_session_maker
from repositories.news import NewsRepository


def set_news_format(text: str):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            payload = kwargs.get('payload')

            if text:
                user_id = payload['user_id']
                async with get_session_maker().begin() as session:
                    receiver_id = kwargs.get('id', -1)
                    await NewsRepository(session).add_news(text, user_id, receiver_id)
                    await session.commit()
                
            return await func(*args, **kwargs)
        return wrapper
    return decorator
