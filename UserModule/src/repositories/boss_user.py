import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

from models.boss_user import BossUser
from models.boss_session import BossSession


class BossUserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session

    async def setup_boss_user(self, id: int, user_id: int):
        tablename = BossUser.__tablename__
        stmt = sa.text('''
        INSERT INTO {0} (user_id, boss_id) 
        SELECT {1}, {2} WHERE NOT EXISTS (SELECT 1 
        FROM {0} WHERE user_id={1} AND boss_id={2})
        '''.format(tablename, user_id, id))

        await self.session.execute(stmt)

    async def update_damage(self, id: int, user_id: int, damage: int):
        boss_tablename = BossUser.__tablename__

        stmt = sa.text('''
        UPDATE {0}
        SET damage={1}
        WHERE boss_id={2} AND user_id={3} AND damage < {1}
        '''.format(boss_tablename, damage, id, user_id))
        
        await self.session.execute(stmt)
    
    async def update_boss_user(self, id: int, user_id: int, level: int):
        boss_tablename = BossUser.__tablename__
        boss_session_tablename = BossSession.__tablename__

        stmt = sa.text('''
        UPDATE {0}
        SET victories=victories+1, 
            achievements_{1}=1
        WHERE boss_id={3} AND user_id={2}
        '''.format(boss_tablename, level, user_id, id))
    