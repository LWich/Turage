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

    async def has_enough_cards(self, jail_id: int, category_id: int, user_id: int):
        users_cards_tablename = cards_user.CardsUser.__tablename__
        category_tablename = cards_category.CardsCategory.__tablename__
        stmt = sa.text('''
        SELECT EXISTS(
            SELECT 1 FROM {0} WHERE user_id={1} AND 
            amount_1 >= 1 AND amount_2 >= 1 AND 
            amount_3 >= 1 AND amount_4 >= 1 AND 
            amount_5 >= 1 AND amount_6 >= 1 AND 
            amount_7 >= 1 AND category_id=(SELECT id 
            FROM {2} WHERE jail_id={3} AND id={4})
        )
        '''.format(users_cards_tablename, user_id, category_tablename, jail_id, category_id))
        row = await self.session.execute(stmt)
        return row.first()[0]
    
    async def update_cards(self, jail_id: int, user_id: int):
        users_cards_tablename = cards_user.CardsUser.__tablename__
        category_tablename = cards_category.CardsCategory.__tablename__
        stmt = sa.text('''
        UPDATE {0} 
        SET amount_1=amount_1-1, amount_2=amount_2-1, amount_3=amount_3-1,
        amount_4=amount_4-1, amount_5=amount_5-1, amount_6=amount6-1,
        amount_7=amount_7-1 
        WHERE user_id={1} AND category_id=(SELECT category_id FROM {2} WHERE jail_id={3})
        '''.format(users_cards_tablename, user_id, category_tablename, jail_id))
        await self.session.execute(stmt)
    
    async def select_rewards(self, jail_id: int, category_id: int):
        category_tablename = cards_category.CardsCategory.__tablename__
        stmt = sa.text('''
        SELECT sugar, cigarettes FROM {0} 
        WHERE jail_id={1} AND id={2}
        '''.format(category_tablename, jail_id, category_id))
        row = await self.session.execute(stmt)
        return row.first()

    async def get_all_rewards(self, user_id: int):
        cards_user_tablename = cards_user.CardsUser.__tablename__
        category_tablename = cards_category.CardsCategory.__tablename__
        resources_tablename = resources.Resources.__tablename__
        stmt = sa.text('''
        WITH cte AS (
            SELECT {0}.category_id, {1} AS user_id, {2}.sugar, {2}.cigarettes,
            {0}.amount_1 - 1 AS amount_1,
            {0}.amount_2 - 1 AS amount_2,
            {0}.amount_3 - 1 AS amount_3,
            {0}.amount_4 - 1 AS amount_4,
            {0}.amount_5 - 1 AS amount_5,
            {0}.amount_6 - 1 AS amount_6
            FROM {0}
            INNER JOIN {2} ON {0}.category_id = {2}.id
            WHERE {0}.amount_1 >= 1 AND {0}.amount_2 >= 1 AND {0}.amount_3 >= 1 AND
            {0}.amount_4 >= 1 AND {0}.amount_5 >= 1 AND {0}.amount_6 >= 1
        ),
        updated_cards_users AS (
            UPDATE {0}
            SET
                amount_1 = cte.amount_1,
                amount_2 = cte.amount_2,
                amount_3 = cte.amount_3,
                amount_4 = cte.amount_4,
                amount_5 = cte.amount_5,
                amount_6 = cte.amount_6
            FROM cte
            WHERE {0}.category_id = cte.category_id AND {0}.user_id = cte.user_id
            RETURNING {0}.category_id, {0}.user_id
        )
        UPDATE {3} r
        SET sugar=r.sugar + (SELECT SUM(cte.sugar) FROM cte WHERE cte.user_id = r.user_id),
            cigarettes=r.cigarettes + (SELECT SUM(cte.cigarettes) FROM cte WHERE cte.user_id = r.user_id)
        FROM cte
        WHERE {3}.user_id = cte.user_id
        '''.format(cards_user_tablename, user_id, category_tablename,
                   resources_tablename))
        await self.session.execute(stmt)
    
    async def add_card(self, category_id: int, card_id: int, user_id: int):
        users_cards_tablename = cards_user.CardsUser.__tablename__
        stmt = sa.text('''
        UPDATE {0} 
        SET amount_{1}=amount_{1}+1 
        WHERE user_id={2} AND category_id={3}
        '''.format(users_cards_tablename, card_id, user_id, category_id))
        await self.session.execute(stmt)
    