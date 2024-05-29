import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

import models.jail as jail
import models.cards_category as cards_category
import models.cards_user as cards_user


class CardsRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session

    async def select_jails_cards(self, user_id: int):
        jail_tablename = jail.Jail.__tablename__
        category_tablename = cards_category.CardsCategory.__tablename__
        users_cards_tablename = cards_user.CardsUser.__tablename__
        stmt = sa.text('''
        SELECT {0}.id AS jail_id, {0}.name AS jail_name,
        {1}.id AS category_id, {1}.sugar AS sugar, {1}.cigarettes AS cigarettes, 
        {2}.amount_1 AS amount_1, {2}.amount_2 AS amount_2, {2}.amount_3 AS amount_3, 
        {2}.amount_4 AS amount_4, {2}.amount_5 AS amount_5, {2}.amount_6 AS amount_6, 
        {2}.amount_7 AS amount_7
        FROM {0}
        JOIN {1} ON {0}.id = {1}.jail_id
        JOIN {2} ON {1}.id = {2}.category_id AND {2}.user_id={3}
        '''.format(jail_tablename, category_tablename, 
                   users_cards_tablename, user_id))
        rows = await self.session.execute(stmt)
        return rows 
    