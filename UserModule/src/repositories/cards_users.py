import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

import models.resources as resources
import models.cards_user as cards_user
import models.cards_category as cards_category
import models.jail as jail


class CardsUsersRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session

    async def insert_cards_user(self, user_id: int):
        users_cards_tablename = cards_user.CardsUser.__tablename__
        category_tablename = cards_category.CardsCategory.__tablename__
        stmt = sa.text('''
        INSERT INTO {0} (category_id, user_id)
        SELECT id, {2} AS user_id FROM {1}
        '''.format(users_cards_tablename, category_tablename, user_id))
        await self.session.execute(stmt)

    async def has_enough_cards(self, category_id: int, user_id: int):
        users_cards_tablename = cards_user.CardsUser.__tablename__
        stmt = sa.text('''
        SELECT EXISTS(
            SELECT 1 FROM {0} WHERE user_id={1} AND 
            amount_1 >= 1 AND amount_2 >= 1 AND 
            amount_3 >= 1 AND amount_4 >= 1 AND 
            amount_5 >= 1 AND amount_6 >= 1 AND 
            amount_7 >= 1 AND category_id={2}
        )
        '''.format(users_cards_tablename, user_id, category_id))
        row = await self.session.execute(stmt)
        return row.first()[0]
    
    async def update_cards(self, user_id: int, category_id: int):
        users_cards_tablename = cards_user.CardsUser.__tablename__
        stmt = sa.text('''
        UPDATE {0} 
        SET amount_1=amount_1-1, amount_2=amount_2-1, amount_3=amount_3-1,
        amount_4=amount_4-1, amount_5=amount_5-1, amount_6=amount_6-1,
        amount_7=amount_7-1 
        WHERE user_id={1} AND category_id={2}
        '''.format(users_cards_tablename, user_id, category_id))
        await self.session.execute(stmt)
    
    async def select_rewards(self, category_id: int):
        category_tablename = cards_category.CardsCategory.__tablename__
        stmt = sa.text('''
        SELECT sugar, cigarettes FROM {0} 
        WHERE id={1}
        '''.format(category_tablename, category_id))
        row = await self.session.execute(stmt)
        return row.first()
    
    async def get_min_values(self, user_id: int):
        cards_user_tablename = cards_user.CardsUser.__tablename__
        category_tablename = cards_category.CardsCategory.__tablename__
        stmt = sa.text('''
        SELECT
        {0}.id,
        {2}.sugar,
        {2}.cigarettes,
        LEAST({0}.amount_1, {0}.amount_2, {0}.amount_3, {0}.amount_4, {0}.amount_5, {0}.amount_6, {0}.amount_7) AS min_value
        FROM {0}
        INNER JOIN {2} ON {0}.category_id = {2}.id
        WHERE {0}.amount_1 >= 1 AND {0}.amount_2 >= 1 AND {0}.amount_3 >= 1 AND
        {0}.amount_4 >= 1 AND {0}.amount_5 >= 1 AND {0}.amount_6 >= 1 AND {0}.amount_7 >= 1 AND user_id={1}
        '''.format(cards_user_tablename, user_id, category_tablename))
        rows = await self.session.execute(stmt)
        return rows

    async def update_amount(self, id: int, min_value: int):
        cards_user_tablename = cards_user.CardsUser.__tablename__
        stmt = sa.text('''
        UPDATE {0}
        SET
        amount_1 = amount_1 - {2},
        amount_2 = amount_2 - {2},
        amount_3 = amount_3 - {2},
        amount_4 = amount_4 - {2},
        amount_5 = amount_5 - {2},
        amount_6 = amount_6 - {2},
        amount_7 = amount_7 - {2}
        WHERE {0}.id = {1}
        '''.format(cards_user_tablename, id, min_value))
        await self.session.execute(stmt)
    
    async def add_card(self, category_id: int, card_id: int, user_id: int):
        users_cards_tablename = cards_user.CardsUser.__tablename__
        stmt = sa.text('''
        UPDATE {0} 
        SET amount_{1}=amount_{1}+1 
        WHERE user_id={2} AND category_id={3}
        '''.format(users_cards_tablename, card_id, user_id, int(category_id)))
        await self.session.execute(stmt)
    