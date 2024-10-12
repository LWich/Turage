from datetime import datetime 
from typing import List

import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

import models.commons_user as commons_user


class CommonsUserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session

    async def delete_common(self, id: int, user_id: int): 
        stmt = sa.delete(commons_user.CommonsUser) \
            .where(commons_user.CommonsUser.user_id == user_id, 
                   commons_user.CommonsUser.common_id == id)
        await self.session.execute(stmt)

    async def get_users_commons(self, user_id: int) -> List[commons_user.CommonsUser]:
        stmt = sa.select(commons_user.CommonsUser) \
            .where(commons_user.CommonsUser.user_id == user_id)
        scalars = await self.session.scalars(stmt)
        return scalars.all()

    async def get_user_common_by_id(self, id: int, user_id: int) -> commons_user.CommonsUser:
        stmt = sa.select(commons_user.CommonsUser) \
            .where(commons_user.CommonsUser.common_id == id, 
                   commons_user.CommonsUser.user_id == user_id)
        scalar = await self.session.scalar(stmt)
        return scalar

    async def has_common(self, user_id: int, common_id: int) -> bool:
        tablename = commons_user.CommonsUser.__tablename__
        stmt = sa.text('''
        SELECT EXISTS (SELECT 1 FROM {0} WHERE user_id={1} AND common_id={2} AND days<>0)
        '''.format(tablename, user_id, common_id))
        row = await self.session.execute(stmt)
        return row.first()[0]

    async def insert_common(self, user_id: int, common_id: int, days: int=-1) -> None:
        tablename = commons_user.CommonsUser.__tablename__
        if days == -1:
            stmt = sa.text('''
            INSERT INTO {0} (user_id, common_id) 
            SELECT {1}, {2}  WHERE NOT EXISTS (SELECT 1 
            FROM {0} WHERE user_id={1} AND common_id={2})
            '''.format(tablename, user_id, common_id))
        else:
            stmt = sa.text('''
            INSERT INTO {0} (user_id, common_id, days) 
            SELECT {1}, {2}, {3} AS days  WHERE NOT EXISTS (SELECT 1 
            FROM {0} WHERE user_id={1} AND common_id={2})
            '''.format(tablename, user_id, common_id, days))
        await self.session.execute(stmt)
    
    async def update_take_common(self, user_id: int, common_id: int) -> int:
        tablename = commons_user.CommonsUser.__tablename__
        today = datetime.today().strftime('%Y-%m-%d')
        stmt = sa.text('''
        UPDATE {0} SET take_date=\'{1}\', days=days-1
        WHERE user_id={2} AND common_id={3}
        RETURNING days
        '''.format(tablename, today, user_id, common_id))
        row = await self.session.execute(stmt)
        return row.first()[0]
    
    async def select_take(self, user_id: int, common_id: int):
        stmt = sa.select(commons_user.CommonsUser.take_date) \
            .where(commons_user.CommonsUser.user_id == user_id, commons_user.CommonsUser.common_id == common_id)
        rows = await self.session.execute(stmt)
        return rows.first()[0]
    
    async def select_thief_common(self, user_id: int):
        stmt = sa.select(commons_user.CommonsUser.days).where(
            commons_user.CommonsUser.user_id == user_id,
            commons_user.CommonsUser.common_id == 4
        )
        rows = await self.session.execute(stmt)
        return rows.first()

    async def subtract_day_from_thief_common(self, user_id: int):
        tablename = commons_user.CommonsUser.__tablename__
        stmt = sa.text('''  
        UPDATE {0} SET days=days-1 WHERE user_id={1} AND common_id=4
        '''.format(tablename, user_id))
        await self.session.execute(stmt)
    
    async def add_days_to_common(self, user_id: int, days: int):
        tablename = commons_user.CommonsUser.__tablename__
        stmt = sa.text('''
        UPDATE {0} SET days=days+{1} WHERE user_id={2} AND id=
        (SELECT id FROM {0} WHERE user_id={2} ORDER BY common_id DESC LIMIT 1)
        '''.format(tablename, days, user_id))
        await self.session.execute(stmt)
        