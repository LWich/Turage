import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession
import models.shodnyak as shodnyak
from datetime import datetime
DATE_FMT = "%Y-%m-%d"


class ShodnyakRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_brigades_tasks(self, brigade_id):
        tablename = shodnyak.brigades_and_tasks.__tablename__
        tablename2 = shodnyak.ShodTasks.__tablename__
        stmt = sa.text('''SELECT * FROM {0} JOIN {1} ON task_id=id WHERE brigade_id={2}'''.format(tablename, tablename2, brigade_id))
        res = await self.session.execute(stmt)
        return res

    async def check_task(self, brigade_id, task_id):
        tablename = shodnyak.brigades_and_tasks.__tablename__
        stmt = sa.text('''SELECT done FROM {0} WHERE brigade_id={1} AND task_id={2};'''.format(tablename, brigade_id, task_id))
        res = await self.session.execute(stmt)
        return res.first()

    async def take_task(self, brigade_id, task_id, user_id):
        tablename = shodnyak.brigades_and_tasks.__tablename__
        stmt = sa.text('''UPDATE {0} SET user_id={1} WHERE brigade_id={2} AND task_id={3}'''.format(tablename, user_id, brigade_id, task_id))
        await self.session.execute(stmt)

    async def init_tasks(self):
        tablename = shodnyak.ShodTasks.__tablename__
        for i in range(50):
            stmt = sa.text('''INSERT INTO {0} (id, award, description, cost) VALUES ({1}, 10, 'Test task #{1}', '{2}');'''.format(
                tablename, i, '' if i < 3 else '{"soap": 10}'
            ))
            await self.session.execute(stmt)

    async def check_tasks(self):
        tablename = shodnyak.ShodTasks.__tablename__
        stmt = sa.text('''SELECT * FROM {0}'''.format(tablename))
        res = await self.session.execute(stmt)
        if res.first() is None:
            return False
        return True

    async def add_to_shodnyak(self, brigade_id):
        tablename = shodnyak.brigades_and_tasks.__tablename__
        if not await self.check_tasks():
            await self.init_tasks()
        for task_id in range(50):
            stmt = sa.text('''INSERT INTO {0} (brigade_id, task_id) VALUES ({1}, {2})'''.format(tablename, brigade_id, task_id))
            await self.session.execute(stmt)

    async def done_task(self, brigade_id, task_id):
        tablename = shodnyak.brigades_and_tasks.__tablename__
        stmt = sa.text('''UPDATE {0} SET done=TRUE WHERE brigade_id={1} AND task_id={2}'''.format(tablename, brigade_id, task_id))
        await self.session.execute(stmt)

    async def get_status(self):
        tablename = shodnyak.ShodEvent.__tablename__
        stmt = sa.text('''SELECT start_date, awards_gathering FROM {0}'''.format(tablename))
        res = await self.session.execute(stmt)
        return res.first()

    async def get_top(self):
        stmt = sa.text('''select brigades_and_tasks.brigade_id, sum(shod_tasks.award) as sorted_column from brigades_and_tasks join shod_tasks on brigades_and_tasks.task_id=shod_tasks.id 
                       where done=TRUE group by brigades_and_tasks.brigade_id order by sorted_column desc limit 100''')
        result = await self.session.execute(stmt)
        return result.fetchall()
    
    async def upd_gathering_awards(self, value: bool):
        stmt = sa.update(shodnyak.ShodEvent).values({
            'awards_gathering': value
        })
        await self.session.execute(stmt)
        