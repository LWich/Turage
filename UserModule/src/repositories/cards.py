import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

import models.jail as jail
import models.card as card
import models.cards_category as cards_category
import models.cards_user as cards_user


class CardsRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session

    async def select_jails_cards(self, user_id: int):
        cards_tablename = card.Card.__tablename__
        jail_tablename = jail.Jail.__tablename__
        category_tablename = cards_category.CardsCategory.__tablename__
        users_cards_tablename = cards_user.CardsUser.__tablename__
        stmt = sa.text('''
        SELECT {0}.id AS jail_id, {0}.name AS jail_name, {0}.image AS jail_image,
        {1}.id AS category_id, {1}.sugar AS sugar, {1}.cigarettes AS cigarettes, 
        {2}.amount_1 AS amount_1, (SELECT image FROM {3} WHERE id={2}.card_1_id) AS card_1_image,
        {2}.amount_2 AS amount_2, (SELECT image FROM {3} WHERE id={2}.card_2_id) AS card_2_image,
        {2}.amount_3 AS amount_3, (SELECT image FROM {3} WHERE id={2}.card_3_id) AS card_3_image,
        {2}.amount_4 AS amount_4, (SELECT image FROM {3} WHERE id={2}.card_4_id) AS card_4_image,
        {2}.amount_5 AS amount_5, (SELECT image FROM {3} WHERE id={2}.card_5_id) AS card_5_image,
        {2}.amount_6 AS amount_6, (SELECT image FROM {3} WHERE id={2}.card_6_id) AS card_6_image,
        {2}.amount_7 AS amount_7, (SELECT image FROM {3} WHERE id={2}.card_7_id) AS card_7_image
        FROM {0}
        JOIN {1} ON {0}.id = {1}.jail_id
        JOIN {2} ON {1}.id = {2}.category_id AND {2}.user_id={4}
        '''.format(jail_tablename, category_tablename, 
                   users_cards_tablename, cards_tablename, 
                   user_id))
        rows = await self.session.execute(stmt)
        return rows 

    async def select_chances(self, jail_id: int, category_id: int):
        cards_tablename = card.Card.__tablename__
        category_tablename = cards_category.CardsCategory.__tablename__
        stmt = sa.text('''
        SELECT {0}.id, {1} AS category_id, {0}.chance AS chance
        FROM {0} 
        JOIN {2} ON {2}.id={1} AND {2}.jail_id={3};
        '''.format(cards_tablename, category_id, category_tablename, jail_id))
        rows = await self.session.execute(stmt)
        return rows 
        