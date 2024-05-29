import sqlalchemy as sa 

import storage.db as db 


class CardsUser(db.Base):
    __tablename__ = 'cards_users'
    id = sa.Column('id', sa.Integer, primary_key=True)
    category_id = sa.Column('category_id', sa.Integer)
    user_id = sa.Column('user_id', sa.Integer)
    amount_1 = sa.Column('amount_1', sa.Integer)
    amount_2 = sa.Column('amount_2', sa.Integer)
    amount_3 = sa.Column('amount_3', sa.Integer)
    amount_4 = sa.Column('amount_4', sa.Integer)
    amount_5 = sa.Column('amount_5', sa.Integer)
    amount_6 = sa.Column('amount_6', sa.Integer)
    amount_7 = sa.Column('amount_7', sa.Integer)
