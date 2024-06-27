import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

from models.cups_session import CupsSession


class CupsSessionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session

    async def setup_session(self, user_id: int, cups: dict):
        values = {
            'user_id': user_id
        }
        values.update(cups)
        stmt = sa.insert(CupsSession).values(values)
        await self.session.execute(stmt)
    
    async def delete_session(self, user_id: int):
        stmt = sa.delete(CupsSession).where(
            CupsSession.user_id == user_id
        )
        await self.session.execute(stmt)

    async def has_session(self, user_id: int):
        tablename = CupsSession.__tablename__
        stmt = sa.text('''
        SELECT EXISTS (SELECT 1 FROM {0} WHERE user_id={1})
        '''.format(tablename, user_id))
        rows = await self.session.execute(stmt)
        return rows.first()[0]
    
    async def select_session(self, user_id: int) -> CupsSession:
        stmt = sa.select(CupsSession).where(
            CupsSession.user_id == user_id
        )
        scalar = await self.session.scalar(stmt)
        return scalar
    
    async def open_cup(self, cup_id: int, user_id: int) -> str:
        tablename = CupsSession.__tablename__
        stmt = sa.text('''
        UPDATE {0}
        SET cup_{1}_is_open=true
        WHERE user_id={2}
        RETURNING cup_{1}
        '''.format(tablename, cup_id, user_id))
        rows = await self.session.execute(stmt)
        return rows.first()[0]

    async def select_resources(self, user_id: int):
        tablename = CupsSession.__tablename__
        stmt = sa.text('''
        SELECT 
            CASE WHEN cup_1_is_open THEN cup_1 ELSE NULL END AS cup_1,
            CASE WHEN cup_2_is_open THEN cup_2 ELSE NULL END AS cup_2,
            CASE WHEN cup_3_is_open THEN cup_3 ELSE NULL END AS cup_3,
            CASE WHEN cup_4_is_open THEN cup_3 ELSE NULL END AS cup_3,
            CASE WHEN cup_5_is_open THEN cup_3 ELSE NULL END AS cup_3,
            CASE WHEN cup_6_is_open THEN cup_3 ELSE NULL END AS cup_3,
            CASE WHEN cup_7_is_open THEN cup_3 ELSE NULL END AS cup_3,
            CASE WHEN cup_8_is_open THEN cup_3 ELSE NULL END AS cup_3,
            CASE WHEN cup_9_is_open THEN cup_3 ELSE NULL END AS cup_3,
            CASE WHEN cup_10_is_open THEN cup_3 ELSE NULL END AS cup_3,
            CASE WHEN cup_11_is_open THEN cup_3 ELSE NULL END AS cup_3,
            CASE WHEN cup_12_is_open THEN cup_3 ELSE NULL END AS cup_3
        FROM {0}
        WHERE user_id={1}
        '''.format(tablename, user_id))
        rows = await self.session.execute(stmt)
        return rows.first()
    