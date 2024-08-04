import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

from models.boss import Boss
from models.boss_keys import BossKeys


class BossKeysRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session
    
    async def setup_boss_keys(self, id: int, user_id: int, amount: int=0):
        stmt = sa.insert(BossKeys).values({'boss_id': id, 'user_id': user_id, 'amount': amount})
        await self.session.execute(stmt)
    
    async def has_boss_keys(self, id: int, user_id: int):
        boss_keys_tablename = BossKeys.__tablename__
        stmt = sa.text('SELECT EXISTS(SELECT 1 FROM {0} WHERE boss_id={1} AND user_id={2})' \
                       .format(boss_keys_tablename, id, user_id))
        rows = await self.session.execute(stmt)
        return rows.first()[0]

    async def has_enough_keys(self, id: int, user_id: int, keys_sub: int=0):
        boss_tablename = Boss.__tablename__
        boss_keys_tablename = BossKeys.__tablename__
        stmt = sa.text('''
        SELECT (ABS({0}.amount - {4}) - ABS({1}.keys)) AS keys
        FROM {0}
        JOIN {1} ON {1}.id={0}.boss_id
        WHERE {0}.user_id = {2} AND {0}.boss_id = {3}
        '''.format(boss_keys_tablename, boss_tablename, user_id, id, keys_sub))

        rows = await self.session.execute(stmt)
        
        first = rows.first()
        if not first:
            return None 
        first = max(0, first[0])
        return first >= 0
    
    async def substract_keys(self, id: int, user_id: int):
        boss_tablename = Boss.__tablename__
        boss_keys_tablename = BossKeys.__tablename__

        stmt = sa.text('''
        UPDATE {0}
        SET amount=0
        WHERE user_id={3} AND boss_id={2}
        '''.format(boss_keys_tablename, boss_tablename, id, user_id))

        await self.session.execute(stmt)
    
    async def select_boss_keys(self, id: int, user_id: int):
        stmt = sa.select(BossKeys).where(BossKeys.boss_id == id, BossKeys.user_id == user_id)
        scalar = await self.session.scalar(stmt)
        return scalar

    async def get_keys(self, id: int, user_id: int):
        boss_tablename = Boss.__tablename__
        boss_keys_tablename = BossKeys.__tablename__
        stmt = sa.text('''
        UPDATE {0}
        SET amount=amount+1
        WHERE user_id={3} AND boss_id={2}
        '''.format(boss_keys_tablename, boss_tablename, id, user_id))
        await self.session.execute(stmt)
    
    async def get_keys_for_all_bosses(self, user_id: int):
        stmt = sa.update(BossKeys).values({'amount': BossKeys.amount+1}).where(BossKeys.user_id==user_id)
        await self.session.execute(stmt)
