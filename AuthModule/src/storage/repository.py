import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

import models.auth as auth


class SQLAlchemyRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session 
    
    async def insert_session(self, user_id: int, refresh_token: str, expires_in: float, vk_token: str) -> None:
        tablename = auth.AuthSession.__tablename__
        stmt = sa.text('''
        INSERT INTO {0} (user_id, refresh_token, expires_in, vk_token) 
        SELECT {1}, '{2}', {3}, '{4}' WHERE NOT EXISTS (SELECT 1 
        FROM {0} WHERE user_id={1})
        '''.format(tablename, user_id, refresh_token, expires_in, vk_token))
        await self.session.execute(stmt)

    async def get_refresh_token_by_user_id(self,
                                           user_id: int) -> str:
        stmt = sa.select(auth.AuthSession.refresh_token, auth.AuthSession.expires_in).where(
            auth.AuthSession.user_id == user_id
        )
        rows = await self.session.execute(stmt)
        return rows.first()
    
    async def get_data_by_refresh_token(self, refresh_token: str):
        stmt = sa.select(auth.AuthSession).where(auth.AuthSession.refresh_token == refresh_token)

        scalar = await self.session.scalar(stmt)

        return scalar
    
    async def update_refresh_token(self, 
                                   user_id: int,
                                   refresh_token: str, 
                                   expires_in: int):
        stmt = sa.update(auth.AuthSession).values({
            'refresh_token': refresh_token,
            'expires_in': expires_in
        }).where(auth.AuthSession.user_id == user_id)
        await self.session.execute(stmt)
