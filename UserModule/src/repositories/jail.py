import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

import models.user as user
import models.jail as jail
import models.jail_loupes as jail_loupes


class JailRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session 
    
    async def select_jails(self):
        user_table = user.User.__tablename__
        jail_table = jail.Jail.__tablename__
        jail_loupes_table = jail_loupes.JailLoupes.__tablename__
        stmt = sa.text('''
        SELECT {0}.id, {0}.name, COALESCE((
            SELECT {1}.image FROM {1} 
            INNER JOIN {2} ON {1}.id = {2}.user_id
            WHERE {2}.jail_id = {0}.id 
            ORDER BY ({2}.amount_1 + {2}.amount_2 + {2}.amount_3 + {2}.amount_4 + {2}.amount_5 + {2}.amount_6 + {2}.hodki * 20 * 6) DESC
            LIMIT 1
        ), '') AS user_image
        FROM {0} 
        LEFT JOIN {2} ON {0}.id = {2}.jail_id 
        '''.format(jail_table, user_table, jail_loupes_table))
        rows = await self.session.execute(stmt)
        return rows 

    async def select_energy(self, id: int):
        stmt = sa.select(jail.Jail.energy) \
            .where(jail.Jail.id == id)
        rows = await self.session.execute(stmt)
        return rows.first()[0]

    