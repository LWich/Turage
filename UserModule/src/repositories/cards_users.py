import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

import models.cards_user as cards_user
import models.cards_category as cards_category
import models.card as card
import models.jail as jail


class CardsUsersRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session

    async def insert_cards_user(self, user_id: int):
        cards_tablename = card.Card.__tablename__
        users_cards_tablename = cards_user.CardsUser.__tablename__
        category_tablename = cards_category.CardsCategory.__tablename__
        stmt = sa.text('''
        INSERT INTO {0} (category_id, user_id, card_1_id, card_2_id, card_3_id, 
        card_4_id, card_5_id, card_6_id, card_7_id)
        SELECT category_id, user_id,
        (SELECT id FROM {2} WHERE category_id=cc.category_id ORDER BY id LIMIT 1) AS card_1_id,
        (SELECT id FROM {2} WHERE category_id=cc.category_id ORDER BY id LIMIT 1 OFFSET 1) AS card_2_id,
        (SELECT id FROM {2} WHERE category_id=cc.category_id ORDER BY id LIMIT 1 OFFSET 2) AS card_3_id,
        (SELECT id FROM {2} WHERE category_id=cc.category_id ORDER BY id LIMIT 1 OFFSET 3) AS card_4_id,
        (SELECT id FROM {2} WHERE category_id=cc.category_id ORDER BY id LIMIT 1 OFFSET 4) AS card_5_id,
        (SELECT id FROM {2} WHERE category_id=cc.category_id ORDER BY id LIMIT 1 OFFSET 5) AS card_6_id,
        (SELECT id FROM {2} WHERE category_id=cc.category_id ORDER BY id LIMIT 1 OFFSET 6) AS card_7_id 
        FROM (SELECT DISTINCT id AS category_id FROM {1}) cc 
        CROSS JOIN (SELECT {3} AS user_id)
        '''.format(users_cards_tablename, category_tablename, 
                   cards_tablename, user_id))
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
    