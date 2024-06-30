from datetime import datetime

import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

from models.news import News
from models.user import User


class NewsRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session 
    
    async def add_news(self, text: str, user_id: int, receiver: int=-1):
        values = {
            'text': text, 
            'user_id': user_id,
            'datetime': datetime.today()
        }
        if receiver != -1:
            values['receiver'] = receiver
        stmt = sa.insert(News).values(values)

        await self.session.execute(stmt)

    async def select_news(self, user_id: int):
        news_tablename = News.__tablename__
        users_tablename= User.__tablename__

        stmt = sa.text('''
        SELECT {0}.text, {1}.image, {1}.first_name, {1}.last_name FROM {0}
        JOIN {1} ON {1}.id = {0}.user_id
        WHERE receiver={2}
        ORDER BY {0}.datetime DESC
        '''.format(news_tablename, users_tablename, user_id))

        rows = await self.session.execute(stmt)

        return rows
    