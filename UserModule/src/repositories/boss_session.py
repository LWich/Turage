import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

from models.boss_session import BossSession
from models.resources import Resources
from models.boss import Boss
from models.user import User


class BossSessionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session

    async def setup_boss_session(self, id: int, user_id: int, level: int, time_count: int):
        cof = 3 * level - 3 if level > 1 else level

        session_table = BossSession.__tablename__
        boss_table = Boss.__tablename__

        stmt = sa.text('''
        INSERT INTO {0} (boss_id, user_id, health, time, level) 
        SELECT {2} AS boss_id, {1} AS user_id, (health*{3}) AS health, time + INTERVAL '30 minutes' * {6} AS time, {5} AS level
        FROM {4}
        WHERE id={2}
        RETURNING health, time
        '''.format(session_table, user_id, id, cof, boss_table, level, time_count))

        rows = await self.session.execute(stmt)

        return rows.first()

    async def select_session(self, id: int, user_id: int):
        session_tablename = BossSession.__tablename__
        resources_tablename = Resources.__tablename__

        stmt = sa.text('''
        SELECT {0}.health, {0}.time, {1}.makeshift, {1}.knife, {1}.poison 
        FROM {0}
        JOIN {1} ON {1}.user_id = {2}
        WHERE {0}.user_id={2} AND {0}.boss_id={3}
        '''.format(session_tablename, resources_tablename, user_id, id))

        rows = await self.session.execute(stmt)

        return rows.first()
    
    async def has_session(self, id: int, user_id: int):
        tablename = BossSession.__tablename__ 

        stmt = sa.text('''
        SELECT EXISTS(SELECT 1 FROM {0} WHERE user_id={1} AND boss_id={2})
        '''.format(tablename, user_id, id))

        rows = await self.session.execute(stmt)

        return rows.first()[0]
    
    async def get_damage_by_kulak(self, id: int, user_id: int):
        sesssion_tablename = BossSession.__tablename__ 
        resources_tablename = Resources.__tablename__
        
        stmt = sa.text('''
        UPDATE {0}
        SET health=health-(SELECT strength FROM {1} WHERE user_id={2})
        WHERE user_id={2} AND boss_id={3}
        RETURNING health
        '''.format(sesssion_tablename, resources_tablename, user_id, id))
        
        rows = await self.session.execute(stmt)

        return rows.first()[0]
    
    async def get_damage(self, id: int, user_id: int, damage: int):
        tablename = BossSession.__tablename__

        stmt = sa.text('''
        UPDATE {0}
        SET health=health-{1}
        WHERE user_id={2} AND boss_id={3}
        '''.format(tablename, damage, user_id, id))
        
        await self.session.execute(stmt)

    async def delete_session(self, id: int, user_id: int):
        stmt = sa.delete(BossSession) \
            .where(BossSession.boss_id == id, 
                   BossSession.user_id == user_id)

        await self.session.execute(stmt)

    async def select_boss_data(self, id: int, user_id: int):
        boss_tablename = Boss.__tablename__
        boss_session_tablename = BossSession.__tablename__

        stmt = sa.text('''
        SELECT {0}.health, {0}.time, {1}.poison, {1}.makeshift, {1}.knife
        FROM {0}
        JOIN {1} ON {1}.id = {2}
        WHERE {0}.user_id={3} AND {0}.boss_id={2}
        '''.format(boss_session_tablename, boss_tablename, id, user_id))

        rows = await self.session.execute(stmt)

        return rows.first()

    async def get_level(self, id: int, user_id: int):
        stmt = sa.select(BossSession.level).where(BossSession.boss_id == id,
                                                  BossSession.user_id == user_id)
        
        rows = await self.session.execute(stmt)

        return rows.first()[0]
        
    async def update_damage(self, id: int, user_id: int, damage: int):
        boss_tablename = BossSession.__tablename__

        stmt = sa.text('''
        UPDATE {0}
        SET damage={1}
        WHERE boss_id={2} AND user_id={3} AND damage < {1}
        '''.format(boss_tablename, damage, id, user_id))
        
        await self.session.execute(stmt)

    async def get_top_damage(self, id: int):
        boss_session_tablename = BossSession.__tablename__
        user_tablename = User.__tablename__

        stmt = sa.text('''
        SELECT {0}.damage, {1}.image FROM {0}
        JOIN {1} ON {1}.id = {0}.user_id
        WHERE {0}.boss_id = {2}
        ORDER BY {0}.damage DESC
        '''.format(boss_session_tablename, user_tablename, id))

        rows = await self.session.execute(stmt)

        return rows 
    