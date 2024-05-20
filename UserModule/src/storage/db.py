from functools import lru_cache

from sqlalchemy import MetaData, create_engine
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.ext.asyncio.session import async_sessionmaker

import config

def get_async_engine():
    return create_async_engine(config.get_postgres_async_url())

def get_engine():
    return create_engine(config.get_postgres_url())

@lru_cache
def get_session_maker() -> async_sessionmaker:
    engine = get_async_engine()
    return async_sessionmaker(engine, autoflush=False, autocommit=False)


async def get_session():
    cached_sessionmaker = get_session_maker()
    async with cached_sessionmaker.begin() as session:
        yield session

class Base(DeclarativeBase):
    pass
