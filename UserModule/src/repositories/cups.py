import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

from models.cups import Cups
from models.user import User


class CupsRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session

    async def setup_cups(self, user_id: int):
        tablename = Cups.__tablename__
        stmt = sa.text('''
        INSERT INTO {0} (user_id) 
        SELECT {1} WHERE NOT EXISTS (SELECT 1 
        FROM {0} WHERE user_id={1})
        '''.format(tablename, user_id))
        await self.session.execute(stmt)
    
    async def increament_games(self, user_id: int):
        tablename = Cups.__tablename__
        stmt = sa.text('''
        UPDATE {0}
        SET total_games=total_games+1
        WHERE user_id={1}
        '''.format(tablename, user_id))
        await self.session.execute(stmt)
    
    async def select_last_jackpot(self):
        cups_tablename = Cups.__tablename__
        user_tablename = User.__tablename__
        stmt = sa.text('''
        SELECT {1}.image, {0}.jackpot_date FROM {0}
        JOIN {1} ON {0}.user_id={1}.id 
        ORDER BY {0}.jackpot_date DESC
        LIMIT 1
        '''.format(cups_tablename, user_tablename))
        rows = await self.session.execute(stmt)
        return rows.first()

    async def select_top(self):
        cups_tablename = Cups.__tablename__
        user_tablename = User.__tablename__
        stmt = sa.text('''
        SELECT {1}.image, {0}.total_games FROM {0}
        JOIN {1} ON {0}.user_id={1}.id
        ORDER BY {0}.total_games DESC
        '''.format(cups_tablename, user_tablename))
        rows = await self.session.execute(stmt)
        return rows
