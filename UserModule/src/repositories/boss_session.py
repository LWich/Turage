import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

from models.boss_session import BossSession
from models.resources import Resources
from models.boss import Boss
from models.user import User
from models.boss_session_hub import BossSessionHub


class BossSessionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session

    async def setup_boss_session(self, user_id: int, hub_id: int):
        stmt = sa.insert(BossSession).values({'user_id': user_id, 'hub_id': hub_id})
        await self.session.execute(stmt)

    async def select_session(self, user_id: int):
        session_tablename = BossSession.__tablename__
        resources_tablename = Resources.__tablename__

        stmt = sa.text('''
        SELECT {0}.id, {0}.total_knife_damage, {0}.total_poison_damage, {0}.total_makeshift_damage, 
        {0}.hub_id, {0}.damage, {1}.makeshift, {1}.knife, {1}.poison 
        FROM {0}
        JOIN {1} ON {1}.user_id = {2}
        WHERE {0}.user_id={2}
        '''.format(session_tablename, resources_tablename, user_id))

        rows = await self.session.execute(stmt)

        return rows.first()
    
    async def has_session(self, user_id: int):
        tablename = BossSession.__tablename__ 

        stmt = sa.text('''
        SELECT EXISTS(SELECT 1 FROM {0} WHERE user_id={1})
        '''.format(tablename, user_id))

        rows = await self.session.execute(stmt)

        return rows.first()[0]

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
        
    async def update_damage(self, user_id: int, damage: int, type: str=None):
        boss_tablename = BossSession.__tablename__

        if not type:
            stmt = sa.text('''
            UPDATE {0}
            SET damage=damage+{1}
            WHERE user_id={2}
            '''.format(boss_tablename, damage, user_id))
        else:
            stmt = sa.text('''
            UPDATE {0}
            SET total_{3}_damage=total_{3}_damage+{1}
            WHERE user_id={2}
            '''.format(boss_tablename, damage, user_id, type))
        
        await self.session.execute(stmt)
    
    async def delete_session(self, id: int):
        stmt = sa.delete(BossSession).where(BossSession.id == id)
        await self.session.execute(stmt)

    async def get_top_damage(self, id: int, hub_id: int):
        boss_session_tablename = BossSession.__tablename__
        user_tablename = User.__tablename__
        boss_session_hub_tablename = BossSessionHub.__tablename__

        stmt = sa.text('''
        SELECT {0}.damage, {1}.id, {1}.image, {1}.first_name FROM {0}
        JOIN {1} ON {1}.id = {0}.user_id
        JOIN {3} ON {3}.id = {0}.hub_id
        WHERE {3}.boss_id = {2} AND {0}.hub_id = {4}
        ORDER BY {0}.damage DESC
        '''.format(boss_session_tablename, user_tablename, id, boss_session_hub_tablename, hub_id))

        rows = await self.session.execute(stmt)

        return rows 
    
    async def select_users_ids(self, user_id: int):
        boss_session_tablename = BossSession.__tablename__

        stmt = sa.text('''
        SELECT user_id FROM {0}
        WHERE hub_id=(SELECT hub_id FROM {0} WHERE user_id={1} LIMIT 1)
        '''.format(boss_session_tablename, user_id))

        rows = await self.session.execute(stmt)
        return rows