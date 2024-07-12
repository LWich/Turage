from datetime import ( datetime, timedelta )
from typing import List

import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

import models.users_and_items as users_and_items
import models.items as items


class UsersItemsRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session
    
    async def get_item_by_id(self, user_id: int, id: int):
        stmt = sa.select(users_and_items.users_and_items).where(users_and_items.users_and_items.item_id == id, 
                                                                users_and_items.users_and_items.user_id == user_id)
        return await self.session.scalar(stmt)

    async def has_crow(self, id: int):
        user_items_tablename = users_and_items.users_and_items.__tablename__
        items_tablename = items.Items.__tablename__
        stmt = sa.text('''
        SELECT EXISTS(SELECT 1 FROM {0} WHERE user_id={1} AND item_id=(SELECT id FROM {2} WHERE name='crow' LIMIT 1))
        '''.format(user_items_tablename, id, items_tablename))
        rows = await self.session.execute(stmt)
        return rows.first()[0]
    
    async def get_keys(self, id: int):
        user_items_tablename = users_and_items.users_and_items.__tablename__
        items_tablename = items.Items.__tablename__
        stmt = sa.text('''
        SELECT active, expires, item_id FROM {0} WHERE user_id={1} AND item_id=(SELECT id FROM {2} WHERE name='keys' LIMIT 1)
        '''.format(user_items_tablename, id, items_tablename))
        rows = await self.session.execute(stmt)
        return rows.first()
    
    async def add_days_to_keys(self, id: int, days: int=30):
        user_items_tablename = users_and_items.users_and_items.__tablename__
        items_tablename = items.Items.__tablename__
        stmt = sa.text('''
        UPDATE {0}
        SET expires=expires+INTERVAL '{1} days'
        WHERE user_id={2} AND item_id=(SELECT id FROM {3} WHERE name='keys' LIMIT 1)
        '''.format(user_items_tablename, days, id, items_tablename))
        await self.session.execute(stmt)

    async def delete_crow(self, user_id: int):
        user_items_tablename = users_and_items.users_and_items.__tablename__
        items_tablename = items.Items.__tablename__
        stmt = sa.text('''
        DELETE FROM {0}
        WHERE user_id={1} AND item_id=(SELECT id FROM {2} WHERE type='crow' LIMIT 1)
        '''.format(user_items_tablename, user_id, items_tablename))
        await self.session.execute(stmt)

    async def get_crow(self, user_id: int):
        user_items_tablename = users_and_items.users_and_items.__tablename__
        items_tablename = items.Items.__tablename__
        stmt = sa.text('''
        UPDATE {0}
        SET crow=(SELECT id FROM {2} WHERE type='crow' LIMIT 1)
        WHERE user_id={1}
        '''.format(user_items_tablename, user_id, items_tablename))
        await self.session.execute(stmt)

    async def get_inventory(self, id):
        tablename = users_and_items.users_and_items.__tablename__
        stmt = sa.text('''
        SELECT * FROM {0} JOIN items ON items.id={0}.item_id WHERE user_id={1}'''.format(tablename, id))
        res = await self.session.execute(stmt)
        return res
    
    async def check_item(self, user_id, item_id):
        tablename = users_and_items.users_and_items.__tablename__
        stmt = sa.text('''
        SELECT * FROM {0} WHERE user_id={1} AND item_id={2}'''.format(tablename, user_id, item_id))
        res = await self.session.execute(stmt)
        return res.first() is not None

    async def add_item(self, user_id, item_id, amount=0, active=False, expires=None):
        tablename = users_and_items.users_and_items.__tablename__
        if await self.check_item(user_id, item_id):
            stmt = sa.text('''UPDATE {0} SET amount=amount+1 WHERE user_id={1} AND item_id={2}'''.format(tablename, user_id, item_id))
        else:
            values = {
                'user_id': user_id,
                'item_id': item_id,
                'active': active
            }
            if amount:
                values['amount'] = amount
            if expires:
                values['expires'] = expires
            stmt = sa.insert(users_and_items.users_and_items).values(values)
        await self.session.execute(stmt)
    
    async def delete_item(self, user_id, item_id):
        tablename = users_and_items.users_and_items.__tablename__
        stmt = sa.text('''
        DELETE FROM {0} WHERE user_id={1} AND item_id={2}'''.format(tablename, user_id, item_id))
        await self.session.execute(stmt)

    async def set_active(self, user_id, item_id):
        tablename = users_and_items.users_and_items.__tablename__
        if not await self.check_item(user_id, item_id):
            return False
        stmt = sa.text('''UPDATE {0} SET active=FALSE WHERE user_id={1}
                       AND item_id IN (SELECT id FROM items WHERE type=(SELECT type FROM items WHERE id={2}));'''.format(tablename, user_id, item_id))
        await self.session.execute(stmt)
        stmt = sa.text('''UPDATE {0} SET active=TRUE WHERE user_id={1} AND item_id={2};'''.format(tablename, user_id, item_id))
        await self.session.execute(stmt)
        return True
    
    async def set_inactive(self, user_id, item_id):
        tablename = users_and_items.users_and_items.__tablename__
        if not await self.check_item(user_id, item_id):
            return False
        stmt = sa.text('''UPDATE {0} SET active=FALSE WHERE user_id={1} AND item_id={2};'''.format(tablename, user_id, item_id))
        await self.session.execute(stmt)
        return True
    