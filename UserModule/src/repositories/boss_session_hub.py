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

    async def get_damage(self, users_ids, damage: int):
        boss_session_hub_tablename = BossSessionHub.__tablename__
        user_session_tablename = BossSession.__tablename__

        stmt = sa.text('''
        UPDATE {0}
        SET health=health-{2}
        WHERE id IN (SELECT DISTINCT hub_id FROM {1} WHERE user_id IN ({3})) AND level <> 4
        '''.format(boss_session_hub_tablename, user_session_tablename, damage, ', '.join(str(id) for id in users_ids)))
        
        await self.session.execute(stmt)

    async def setup_hub(self, 
                        user_id: int, 
                        boss_id: int, 
                        level: int, 
                        type: str):
        cof = 3 * level - 3 if level > 1 else level
        if level == 4:
            cof = 1

        session_hub_table = BossSessionHub.__tablename__
        boss_table = Boss.__tablename__

        stmt = sa.text('''
        INSERT INTO {0} (boss_id, owner_id, health, level, type) 
        SELECT {2} AS boss_id, {1} AS owner_id, (health*{3}) AS health, {5} AS level, \'{6}\' AS type
        FROM {4}
        WHERE id={2}
        RETURNING id, health
        '''.format(session_hub_table, user_id, boss_id, cof, boss_table, level, type))

        rows = await self.session.execute(stmt)

        return rows.first()
        
    async def active_users(self, id: int):
        tablename = BossSession.__tablename__

        stmt = sa.text('''
        SELECT COUNT(*) FROM {0} WHERE hub_id={1}
        '''.format(tablename, id))

        rows = await self.session.execute(stmt)

        return rows.first()[0]
    