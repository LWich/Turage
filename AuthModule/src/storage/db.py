import os
from functools import lru_cache

from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.ext.asyncio.session import async_sessionmaker
from sqlalchemy import create_engine

from yoyo import ( get_backend, read_migrations )

import config

def get_async_engine():
    return create_async_engine(config.get_async_postgres_url())

def get_engine():
    return create_engine(config.get_postgres_url())

@lru_cache
def get_session_maker() -> async_sessionmaker:
    engine = get_async_engine()
    return async_sessionmaker(engine)


async def get_session():
    cached_sessionmaker = get_session_maker()
    async with cached_sessionmaker.begin() as session:
        yield session


class Base(DeclarativeBase):
    ...


def init_tables():
    url = config.get_postgres_url().replace('+psycopg2', '')
    backend = get_backend(url)
    migrations = read_migrations(os.path.join(os.path.dirname(__file__), '..', '..', 'migrations'))

    with backend.lock():
        backend.apply_migrations(backend.to_apply(migrations))
    