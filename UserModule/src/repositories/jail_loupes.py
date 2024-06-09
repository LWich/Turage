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
    
    async def select_loupe(self, user_id: int, jail_id: int, loupe_id: int):
        tablename = jail_loupes.JailLoupes.__tablename__

        stmt = sa.text('''
        SELECT amount_{0} FROM {1} WHERE user_id={2} AND jail_id={3}
        '''.format(loupe_id, tablename, user_id, jail_id))

        rows = await self.session.execute(stmt)

        return rows.first()[0]

    async def increament_loupes(self, user_id: int, jail_id: int, loupe_id: int) -> int:
        tablename = jail_loupes.JailLoupes.__tablename__
        stmt = sa.text('''
        UPDATE {0} SET amount_{1}=amount_{1}+1 
        WHERE user_id={2} AND jail_id={3}
        RETURNING hodki
        '''.format(tablename, loupe_id, user_id, jail_id))
        rows = await self.session.execute(stmt)
        return rows.first()[0]
    
    async def select_hodki(self, user_id: int, jail_id: int):
        stmt = sa.select(jail_loupes.JailLoupes.hodki).where(jail_loupes.JailLoupes.user_id == user_id,
                                                             jail_loupes.JailLoupes.jail_id == jail_id)
        
        rows = await self.session.execute(stmt)

        return rows.first()[0]
        