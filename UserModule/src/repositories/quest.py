from typing import List
from datetime import datetime

import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

from models.quest import Quest


class QuestRepository:
    def __init__(self, session: AsyncSession):
        self.session: AsyncSession = session 
    
    async def current_quest(self):
        tablename = Quest.__tablename__
        stmt = sa.text('''
        SELECT id, name, type, amount FROM {0}
        ORDER BY date DESC 
        LIMIT 1
        '''.format(tablename))
        rows = await self.session.execute(stmt)
        return rows.first()
