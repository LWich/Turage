import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession
import models.items as items


class ItemsRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session
    
    async def get_by_name(self, name, parameter: str):
        tablename = items.Items.__tablename__
        stmt = sa.text('''
        SELECT {2} FROM {0} WHERE name=\'{1}\''''.format(tablename, name, parameter))
        rows = await self.session.execute(stmt)
        return rows.first()[0]
    
    async def get_by_id(self, id, parameter: str=''):
        tablename = items.Items.__tablename__
        stmt = sa.select(items.Items).where(items.Items.id == id)
        if parameter:
            stmt = sa.text('''
            SELECT {2} FROM {0} WHERE id={1}'''.format(tablename, id, parameter))
        rows = await self.session.execute(stmt)
        return rows.first()[0]
    
    async def get_all_items(self):
        tablename = items.Items.__tablename__
        stmt = sa.text('''SELECT * FROM {0};'''.format(tablename))
        res = await self.session.execute(stmt)
        return res

    async def get_items_by_category(self, category):
        tablename = items.Items.__tablename__
        stmt = sa.text('''SELECT * FROM {0} WHERE type IN {1};'''.format(tablename, str(category)))
        res = await self.session.execute(stmt)
        return res