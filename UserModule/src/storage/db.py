import os
from functools import lru_cache

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.ext.asyncio.session import async_sessionmaker
from sqlalchemy.pool import NullPool

from yoyo import ( get_backend, read_migrations )

import config


def get_async_engine():
    engine = create_async_engine(config.get_postgres_async_url(), echo=True)
    if config.DEBUG:
        engine = create_async_engine(config.get_postgres_async_url(), poolclass=NullPool, echo=True)
    return engine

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

def init_tables():
    url = config.get_postgres_url().replace('+psycopg2', '')
    backend = get_backend(url)
    migrations = read_migrations(os.path.join(os.path.dirname(__file__), '..', '..', 'migrations'))

    with backend.lock():
        backend.apply_migrations(backend.to_apply(migrations))

class Base(DeclarativeBase):
    pass
