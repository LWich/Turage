from datetime import ( datetime, timedelta )
from typing import List

import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession
import models.users_and_items as users_and_items
import models.items as items


class ItemsRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session
    
    async def get_by_name(self, name, parameter: str):
        tablename = items.Items.__tablename__
        stmt = sa.text('''
        SELECT {2} FROM {0} WHERE name={1}'''.format(tablename, name, parameter))
        rows = await self.session.execute(stmt)
        return rows.first().cost
    
    async def get_by_id(self, id, parameter: str):
        tablename = items.Items.__tablename__
        stmt = sa.text('''
        SELECT {2} FROM {0} WHERE id={1}'''.format(tablename, id, parameter))
        rows = await self.session.execute(stmt)
        return rows.first().cost