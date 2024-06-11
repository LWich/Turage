from datetime import datetime

import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

from models.news import News
from models.user import User


class NewsRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session 
    
    async def add_news(self, text: str, user_id: int):
        stmt = sa.insert(News).values({
            'text': text, 
            'user_id': user_id,
            'datetime': datetime.today()
        })

        await self.session.execute(stmt)

    async def select_news(self):
        news_tablename = News.__tablename__
        users_tablename= User.__tablename__

        stmt = sa.text('''
        SELECT {0}.text, {1}.image, {1}.first_name, {1}.last_name FROM {0}
        JOIN {1} ON {1}.id = {0}.user_id
        ORDER BY {0}.datetime DESC
        '''.format(news_tablename, users_tablename))

        rows = await self.session.execute(stmt)

        return rows
    