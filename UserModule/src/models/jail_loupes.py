import sqlalchemy as sa

import storage.db as db


class JailLoupes(db.Base):
    __tablename__ = 'jail_loupes'
    id = sa.Column('id', sa.Integer, primary_key=True, autoincrement=True)
    jail_id = sa.Column('jail_id', sa.Integer)
    user_id = sa.Column('user_id', sa.Integer)
    hodki = sa.Column('hodki', sa.Integer)
    amount_1 = sa.Column('amount_1', sa.Integer, default=0)
    amount_2 = sa.Column('amount_2', sa.Integer, default=0)
    amount_3 = sa.Column('amount_3', sa.Integer, default=0)
    amount_4 = sa.Column('amount_4', sa.Integer, default=0)
    amount_5 = sa.Column('amount_5', sa.Integer, default=0)
    amount_6 = sa.Column('amount_6', sa.Integer, default=0)
    