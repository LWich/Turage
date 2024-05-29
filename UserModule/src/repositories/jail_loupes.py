from typing import List

import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

import models.jail_loupes as jail_loupes


class JailLoupesRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session 

    async def select_loupes(self, jail_id: int, user_id: int) -> jail_loupes.JailLoupes:
        stmt = sa.select(jail_loupes.JailLoupes).where(jail_loupes.JailLoupes.jail_id == jail_id,
                                                       jail_loupes.JailLoupes.user_id == user_id)
        scalar = await self.session.scalar(stmt)
        return scalar

    async def insert_loupes(self, user_id: int, jail_id: int):
        tablename = jail_loupes.JailLoupes.__tablename__
        stmt = sa.text('''
        INSERT INTO {0} (user_id, jail_id) 
        SELECT {1}, {2} WHERE NOT EXISTS (SELECT 1 
        FROM {0} WHERE user_id={1} AND jail_id={2})
        '''.format(tablename, user_id, jail_id))
        await self.session.execute(stmt)

    async def increament_loupes(self, user_id: int, jail_id: int, loupe_id: int):
        tablename = jail_loupes.JailLoupes.__tablename__
        stmt = sa.text('''
        UPDATE {0} SET amount_{1}=amount_{1}+1 
        WHERE user_id={2} AND jail_id={3}
        '''.format(tablename, loupe_id, user_id, jail_id))
        await self.session.execute(stmt)
        