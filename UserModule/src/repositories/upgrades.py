import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

import models.upgrades as upgrades_model


class UpgradesRepository:

    def __init__(self, session: AsyncSession):
        self.session: AsyncSession = session

    async def get_levels(self, user_id, names):
        tablename = upgrades_model.Upgrades.__tablename__
        stmt = sa.text('''SELECT {1} FROM {0} WHERE user_id={2}'''.format(tablename, ",".join(names), user_id))
        res = await self.session.execute(stmt)
        return res.first()
    
    async def setup_table(self, user_id):
        tablename = upgrades_model.Upgrades.__tablename__
        stmt = sa.text('''INSERT INTO {0} (user_id)
                          SELECT {1} WHERE NOT EXISTS (SELECT 1 
                          FROM {0} WHERE user_id={1})'''.format(tablename, user_id))
        await self.session.execute(stmt)

    async def check_table(self, user_id):
        tablename = upgrades_model.Upgrades.__tablename__
        stmt = sa.text('''SELECT user_id FROM {0} WHERE user_id = {1}'''.format(tablename, user_id))
        res = await self.session.execute(stmt)
        return res.first() is not None

    async def upgrade(self, user_id, name):
        tablename = upgrades_model.Upgrades.__tablename__
        stmt = sa.text('''UPDATE {0} SET {2}={2}+1 WHERE user_id={1}'''.format(tablename, user_id, name))
        await self.session.execute(stmt)