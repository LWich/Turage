from typing import Dict

import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

import models.resources as resources_model


class ResourcesRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session 

    async def insert_resources(self, user_id: int) -> None:
        tablename = resources_model.Resources.__tablename__
        stmt = sa.text('''
        INSERT INTO {0} (user_id) 
        SELECT {1} WHERE NOT EXISTS (SELECT 1 
        FROM {0} WHERE user_id={1})
        '''.format(tablename, user_id))
        await self.session.execute(stmt)

    async def select_resources_by_user_id(self, user_id: int, *resources_list):
        stmt = sa.select(*resources_list) \
            .where(resources_model.Resources.user_id == user_id)
        rows = await self.session.execute(stmt)
        return rows.first()[0]
    
    async def has_enough_resources(self, user_id: int, resources):
        tablename = resources_model.Resources.__tablename__
        keys = list(resources.keys())
        stmt = sa.text('''SELECT ({2}) FROM {0} WHERE user_id={1}'''.format(tablename, user_id, ",".join(keys)))
        res = await self.session.execute(stmt)
        res = res.first()
        for i, key in enumerate(keys):
            if res[i] < resources[key]:
                return False
        return True
    
    async def update_energy(self, user_id: int):
        tablename = resources_model.Resources.__tablename__
        stmt = sa.text('''
        UPDATE {0} SET energy=max_energy WHERE user_id={1}
        '''.format(tablename, user_id))
        await self.session.execute(stmt)
    
    async def update_recources(self, user_id: int, resources: Dict[str, int]):
        tablename = resources_model.Resources.__tablename__
        whereclause = ','.join(f'{resource}={resource}{'+' + str(value) if value >= 0 else value}' for resource, value in resources.items())
        stmt = sa.text('''
        UPDATE {0} 
        SET {1} 
        WHERE user_id={2}
        '''.format(tablename, whereclause, user_id))
        await self.session.execute(stmt)
    