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
        SELECT id, background, health, name, poison, makeshift, knife, toilet_paper, 
        sugar, cigarettes, authority, image, image_2, image_3, image_4,
        item_id, soap, rubles, keys
        FROM {0}
        WHERE type='{4}'
        ORDER BY id
        '''.format(boss_tablename, boss_user_tablename, boss_keys_tablename, user_id, type))
  
        rows = await self.session.execute(stmt)

        return rows
    
    async def select_boss(self, id: int):
        stmt = sa.select(Boss).where(Boss.id == id)

        scalar = await self.session.scalar(stmt)

        return scalar
