import sqlalchemy as sa

import storage.db as db


class CupsSession(db.Base):
    __tablename__ = 'cups_sessions'
    id = sa.Column('id', sa.Integer, primary_key=True, autoincrement=True)
    user_id = sa.Column('user_id', sa.Integer)
    cup_1 = sa.Column('cup_1', sa.String)
    cup_1_is_open = sa.Column('cup_1_is_open', sa.Boolean)
    cup_2 = sa.Column('cup_2', sa.String)
    cup_2_is_open = sa.Column('cup_2_is_open', sa.Boolean)
    cup_3 = sa.Column('cup_3', sa.String)
    cup_3_is_open = sa.Column('cup_3_is_open', sa.Boolean)
    cup_4 = sa.Column('cup_4', sa.String)
    cup_4_is_open = sa.Column('cup_4_is_open', sa.Boolean)
    cup_5 = sa.Column('cup_5', sa.String)
    cup_5_is_open = sa.Column('cup_5_is_open', sa.Boolean)
    cup_6 = sa.Column('cup_6', sa.String)
    cup_6_is_open = sa.Column('cup_6_is_open', sa.Boolean)
    cup_7 = sa.Column('cup_7', sa.String)
    cup_7_is_open = sa.Column('cup_7_is_open', sa.Boolean)
    cup_8 = sa.Column('cup_8', sa.String)
    cup_8_is_open = sa.Column('cup_8_is_open', sa.Boolean)
    cup_9 = sa.Column('cup_9', sa.String)
    cup_9_is_open = sa.Column('cup_9_is_open', sa.Boolean)
    cup_10 = sa.Column('cup_10', sa.String)
    cup_10_is_open = sa.Column('cup_10_is_open', sa.Boolean)
    cup_11 = sa.Column('cup_11', sa.String)
    cup_11_is_open = sa.Column('cup_11_is_open', sa.Boolean)
    cup_12 = sa.Column('cup_12', sa.String)
    cup_12_is_open = sa.Column('cup_12_is_open', sa.Boolean)
