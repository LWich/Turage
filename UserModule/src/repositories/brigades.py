import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession
import models.brigades as brigades
import models.brigades_news as brigades_news
import models.users_and_brigades as users_and_brigades
from datetime import datetime
DATE_FMT = "%Y-%m-%d"


def return_or_None(val):
    if val is None:
        return (None,)
    return val


class Brigades:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_news(self, brigade_id, start_date=None):
        tablename = brigades_news.BrigadesNews.__tablename__
        if start_date is not None:
            stmt = sa.text('''SELECT news, date FROM {0} WHERE brigade_id={1} AND date>='{2}';'''.format(tablename, brigade_id, start_date))
        else:
            stmt = sa.text('''SELECT news, date FROM {0} WHERE brigade_id={1};'''.format(tablename, brigade_id))
        result = await self.session.execute(stmt)
        return result

    async def add_news(self, brigade_id, news, date):
        tablename = brigades_news.BrigadesNews.__tablename__
        stmt = sa.text('''INSERT INTO {0} (brigade_id, news, date) VALUES ({1}, '{2}', '{3}');'''.format(
            tablename, brigade_id, news, date))
        await self.session.execute(stmt)

    async def change_max_members(self, brigade_id):
        tablename = brigades.Brigades.__tablename__
        stmt = sa.text('''UPDATE {0} SET max_members=max_members+1 WHERE id={1};'''.format(tablename, brigade_id))
        await self.session.execute(stmt)
    
    async def create_new(self, name, icon='', arms='', requirements='{}'):
        tablename = brigades.Brigades.__tablename__
        stmt = sa.text('''INSERT INTO {0} (name, icon, arms, requirements) VALUES ('{1}', '{2}', '{3}', '{4}');'''.format(tablename, name, icon, arms, requirements))
        await self.session.execute(stmt)
    
    async def get_by_name(self, name, parameter):
        tablename = brigades.Brigades.__tablename__
        stmt = sa.text('''SELECT {1} FROM {0} WHERE name='{2}';'''.format(tablename, parameter, name))
        res = await self.session.execute(stmt)
        return return_or_None(res.first())
    
    async def change_icon(self, brigade_id, icon):
        tablename = brigades.Brigades.__tablename__
        stmt = sa.text('''UPDATE {0} SET icon='{1}' WHERE id={2};'''.format(tablename, icon, brigade_id))
        await self.session.execute(stmt)

    async def change_arms(self, brigade_id, arms):
        tablename = brigades.Brigades.__tablename__
        stmt = sa.text('''UPDATE {0} SET arms='{1}' WHERE id={2};'''.format(tablename, arms, brigade_id))
        await self.session.execute(stmt)
    
    async def change_name(self, brigade_id, name):
        tablename = brigades.Brigades.__tablename__
        stmt = sa.text('''UPDATE {0} SET name='{1}' WHERE id={2};'''.format(tablename, name, brigade_id))
        await self.session.execute(stmt)
    
    async def get_levels(self, brigade_id):
        tablename = brigades.Brigades.__tablename__
        stmt = sa.text('''SELECT talent_a, talent_b, talent_c FROM {0} WHERE id={1}'''.format(tablename, brigade_id))
        result = await self.session.execute(stmt)
        return result.first()
    
    async def upgrade(self, brigade_id, talent_name):
        tablename = brigades.Brigades.__tablename__
        stmt = sa.text('''UPDATE {0} SET {1}={1}+1 WHERE id={2};'''.format(tablename, talent_name, brigade_id))
        await self.session.execute(stmt)
    
    async def get_members(self, brigade_id):
        tablename = users_and_brigades.users_and_brigades.__tablename__
        stmt = sa.text('''SELECT user_id, role FROM {0} WHERE brigade_id={1};'''.format(tablename, brigade_id))
        result = await self.session.execute(stmt)
        return result.all()
    
    async def add_member(self, brigade_id):
        tablename = brigades.Brigades.__tablename__
        stmt = sa.text('''UPDATE {0} SET members=members+1 WHERE id={1}'''.format(tablename, brigade_id))
        await self.session.execute(stmt)
    
    async def update_role(self, brigade_id, user_id, role):
        tablename = users_and_brigades.users_and_brigades.__tablename__
        stmt = sa.text('''UPDATE {0} SET role='{1}' WHERE brigade_id={2} AND user_id={3};'''.format(tablename, role, brigade_id, user_id))
        await self.session.execute(stmt)
    
    async def user_join(self, brigade_id, user_id, role):
        tablename = users_and_brigades.users_and_brigades.__tablename__
        stmt = sa.text('''INSERT INTO {0} (user_id, brigade_id, role) VALUES ({1}, {2}, '{3}');'''.format(tablename, user_id, brigade_id, role))
        await self.session.execute(stmt)
    
    async def change_name(self, brigade_id, name):
        tablename = brigades.Brigades.__tablename__
        stmt = sa.text('''UPDATE {0} SET name='{1}' WHERE id={2};'''.format(tablename, name, brigade_id))
        await self.session.execute(stmt)

    async def change_requirements(self, brigade_id, req):
        tablename = brigades.Brigades.__tablename__
        stmt = sa.text('''UPDATE {0} SET requirements='{1}' WHERE id={2};'''.format(tablename, req, brigade_id))
        await self.session.execute(stmt)
    
    async def get_brigades(self):
        tablename = brigades.Brigades.__tablename__
        stmt = sa.text('''SELECT id, name, max_members, members, icon, arms, requirements FROM {0};'''.format(tablename))
        return await self.session.execute(stmt)
    
    async def get_role(self, brigade_id, user_id):
        tablename = users_and_brigades.users_and_brigades.__tablename__
        stmt = sa.text('''SELECT role FROM {0} WHERE user_id={1} AND brigade_id={2}'''.format(tablename, user_id, brigade_id))
        res = await self.session.execute(stmt)
        return return_or_None(res.first())

    async def kick_user(self, brigade_id, user_id):
        tablename = users_and_brigades.users_and_brigades.__tablename__
        tablename2 = brigades.Brigades.__tablename__
        stmt = sa.text('''DELETE FROM {0} WHERE user_id={1} AND brigade_id={2}'''.format(tablename, user_id, brigade_id))
        await self.session.execute(stmt)
        stmt = sa.text('''UPDATE {0} SET members=members-1 WHERE id={1}'''.format(tablename2, brigade_id))
        await self.session.execute(stmt)
    
    async def get_brigade(self, user_id):
        tablename = users_and_brigades.users_and_brigades.__tablename__
        stmt = sa.text('''SELECT brigade_id FROM {0} WHERE user_id={1};'''.format(tablename, user_id))
        res = await self.session.execute(stmt)
        return return_or_None(res.first())
    
    async def get_brigade_info(self, brigade_id):
        tablename = brigades.Brigades.__tablename__
        stmt = sa.text('''SELECT id, name, max_members, members, icon, arms, requirements FROM {0} WHERE id={1}'''.format(tablename, brigade_id))
        res = await self.session.execute(stmt)
        return return_or_None(res.first())
    
    async def user_leave(self, user_id, brigade_id):
        tablename = users_and_brigades.users_and_brigades.__tablename__
        tablename2 = brigades.Brigades.__tablename__
        stmt = sa.text('''DELETE FROM {0} WHERE user_id={1}'''.format(tablename, user_id))
        await self.session.execute(stmt)
        stmt = sa.text('''UPDATE {0} SET members=members-1 WHERE id={1}'''.format(tablename2, brigade_id))
        await self.session.execute(stmt)
    
    async def get_attendants(self, brigade_id):
        tablename = users_and_brigades.users_and_brigades.__tablename__
        stmt = sa.text('''SELECT user_id FROM {0} WHERE brigade_id={1} AND role='attendant';'''.format(tablename, brigade_id))
        res = await self.session.execute(stmt)
        return res
    
    async def delete_brigade(self, brigade_id):
        tablename = brigades.Brigades.__tablename__
        stmt = sa.text('''DELETE FROM {0} WHERE id={1};'''.format(tablename, brigade_id))
        await self.session.execute(stmt)
