from datetime import datetime

import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

from models.boss_user import BossUser
from models.user import User
from models.boss_session_hub import BossSessionHub
from models.boss import Boss


class BossUserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session

    async def setup_boss_user(self, id: int, user_id: int):
        tablename = BossUser.__tablename__
        user_tablename = User.__tablename__
        stmt = sa.text('''
        INSERT INTO {0} (user_id, boss_id, boss_limit) 
        SELECT {1}, {2}, (SELECT max_limit FROM {3} WHERE id={1} LIMIT 1) WHERE NOT EXISTS (SELECT 1 
        FROM {0} WHERE user_id={1} AND boss_id={2})
        '''.format(tablename, user_id, id, user_tablename))

        await self.session.execute(stmt)
    
    async def update_boss_user(self, id: int, user_id: int, level: int):
        boss_tablename = BossUser.__tablename__

        stmt = sa.text('''
        UPDATE {0}
        SET victories=victories+1, 
            achievements_{1}=achievements_{1}+1
        WHERE boss_id={3} AND user_id={2}
        '''.format(boss_tablename, level, user_id, id))

        await self.session.execute(stmt)

    async def get_boss_user(self, id: int, user_id: int):
        stmt = sa.select(BossUser).where(BossUser.boss_id == id, BossUser.user_id == user_id)
        scalar = await self.session.scalar(stmt)
        return scalar
    
    async def set_time_boss_user(self, user_id: int, boss_id: int, time_count: int, seconds: int):
        user_boss_table = BossUser.__tablename__
        boss_table = Boss.__tablename__

        today = datetime.today().strftime('%Y-%m-%d %H:%M:%S')

        stmt = sa.text('''
        UPDATE {0}
        SET start_fight=\'{1}\', 
            time=(SELECT time FROM {2} WHERE id={3} LIMIT 1) + INTERVAL '30 minutes' * {4} + INTERVAL '{5} seconds'
        WHERE user_id={6} AND boss_id={3}
        '''.format(user_boss_table, today, boss_table, boss_id, time_count, seconds, user_id))

        await self.session.execute(stmt)
    
    async def add_time(self, user_id: int, boss_id: int, minutes: int=30):
        tablename = BossUser.__tablename__

        stmt = sa.text('''
        UPDATE {0} SET time=time+INTERVAL '{1} minutes' WHERE user_id={2} AND boss_id={3}
        '''.format(tablename, minutes, user_id, boss_id))

        await self.session.execute(stmt)
    
    async def update_limit(self, id: int, user_id: int, limit: int):
        tablename = BossUser.__tablename__
        stmt = sa.text(f'UPDATE {tablename} SET boss_limit=boss_limit-{limit} WHERE boss_id={id} AND user_id={user_id}')
        await self.session.execute(stmt)
    