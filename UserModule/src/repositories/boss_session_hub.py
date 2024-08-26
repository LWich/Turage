from datetime import datetime

import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

from models.boss_session_hub import BossSessionHub
from models.boss_session import BossSession
from models.boss import Boss


class BossSessionHubRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session 

    async def has_hub(self, user_id: int, ids: list[int], level, type, boss_id):
        tablename = BossSessionHub.__tablename__
        stmt = sa.text('''
        SELECT id FROM {0} WHERE (owner_id={1} OR owner_id IN ({2})) AND level={3} AND type=\'{4}\' AND boss_id={5}  LIMIT 1
        '''.format(tablename, user_id, ', '.join(str(id) for id in ids), level, type, boss_id))
        rows = await self.session.execute(stmt)
        return rows.first()

    async def delete_hub(self, id: int):
        stmt = sa.delete(BossSessionHub).where(BossSessionHub.id == id)
        await self.session.execute(stmt)
    
    async def select_hub(self, id: int):
        stmt = sa.select(BossSessionHub).where(BossSessionHub.id == id)
        scalar = await self.session.scalar(stmt)
        return scalar

    async def get_damage(self, id: int, damage: int):
        tablename = BossSessionHub.__tablename__

        stmt = sa.text('''
        UPDATE {0}
        SET health=health-{1}
        WHERE id={2}
        '''.format(tablename, damage, id))
        
        await self.session.execute(stmt)

    async def setup_hub(self, 
                        user_id: int, 
                        boss_id: int, 
                        level: int, 
                        time_count: int, 
                        type: str,
                        seconds: int):
        cof = 3 * level - 3 if level > 1 else level
        if level == 4:
            cof = 1

        session_hub_table = BossSessionHub.__tablename__
        boss_table = Boss.__tablename__

        today = datetime.today().strftime('%Y-%m-%d %H:%M:%S')

        stmt = sa.text('''
        INSERT INTO {0} (boss_id, owner_id, health, time, level, type, start_fight) 
        SELECT {2} AS boss_id, {1} AS owner_id, (health*{3}) AS health, (time + INTERVAL '30 minutes' * {6} + INTERVAL '{9} seconds') AS time, {5} AS level, \'{7}\' AS type, \'{8}\' AS start_fight
        FROM {4}
        WHERE id={2}
        RETURNING id, health, time
        '''.format(session_hub_table, user_id, boss_id, cof, boss_table, level, time_count, type, today, seconds))

        rows = await self.session.execute(stmt)

        return rows.first()
        
    async def active_users(self, id: int):
        tablename = BossSession.__tablename__

        stmt = sa.text('''
        SELECT COUNT(*) FROM {0} WHERE hub_id={1}
        '''.format(tablename, id))

        rows = await self.session.execute(stmt)

        return rows.first()[0]
    
    async def add_time(self, id: int, minutes: int=30):
        tablename = BossSessionHub.__tablename__

        stmt = sa.text('''
        UPDATE {0} SET time=time+INTERVAL '{1} minutes' WHERE id={2}
        '''.format(tablename, minutes, id))

        await self.session.execute(stmt)