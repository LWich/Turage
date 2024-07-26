import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

from models.boss import Boss 
from models.boss_keys import BossKeys
from models.boss_user import BossUser


class BossRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session

    async def select_bosses(self, user_id: int, type: str):
        boss_tablename = Boss.__tablename__
        boss_keys_tablename = BossKeys.__tablename__
        boss_user_tablename = BossUser.__tablename__
        
        stmt = sa.text('''
        SELECT {0}.id, {0}.background, {0}.health, {0}.name, {0}.poison, {0}.makeshift, {0}.knife, {0}.toilet_paper, 
        {0}.sugar, {0}.cigarettes, {0}.authority, {0}.image, {0}.item_id, {0}.soap, {0}.rubles,
        {0}.keys, COALESCE({1}.victories, 0) AS victories, COALESCE({1}.achievements_1, 0) AS achievements_1, 
        COALESCE({1}.achievements_2, 0) AS achievements_2, COALESCE({1}.achievements_3, 0) AS achievements_3, 
        COALESCE({1}.achievements_4, 0) AS achievements_4, COALESCE({2}.amount, 0) AS user_keys FROM {0} 
        LEFT JOIN {1} ON {1}.boss_id = {0}.id AND {1}.user_id = {3}
        LEFT JOIN {2} ON {2}.boss_id = {0}.id AND {1}.user_id = {3}
        WHERE {0}.type='{4}'
        ORDER BY {0}.id, {2}.amount DESC
        '''.format(boss_tablename, boss_user_tablename, boss_keys_tablename, user_id, type))
  
        rows = await self.session.execute(stmt)

        return rows
    
    async def select_boss(self, id: int):
        stmt = sa.select(Boss).where(Boss.id == id)

        scalar = await self.session.scalar(stmt)

        return scalar
